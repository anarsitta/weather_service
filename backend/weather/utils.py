from datetime import datetime
from typing import Optional, Dict, Any, Mapping
import json
import requests

from django.conf import settings
from django.core.cache import cache
from django.db.models import QuerySet
from django.utils.timezone import now as tz_now
from rest_framework.request import Request as DRFRequest
from django.http import HttpResponse

from core.exceptions import BadRequestException, RateLimitExceededException, APIKeyInvalidException
from weather.schemas import UnitType
from weather.constants import TEMPERATURE_UNIT_PARAM


def get_client_ip(request: DRFRequest) -> str:
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def rate_limit_check(ip: str, limit: int = 30, per_seconds: int = 60) -> None:
    key = f'rl:{ip}'
    current = cache.get(key, 0)
    if current >= limit:
        raise RateLimitExceededException(details={'limit_per_minute': limit})
    if current == 0:
        cache.set(key, 1, timeout=per_seconds)
    else:
        cache.incr(key)


def _cache_key_for_city(city: str, unit: UnitType) -> str:
    return f'weather:{unit}:{city.lower()}'


def _get_unit_param(unit: UnitType) -> str:
    unit_param = TEMPERATURE_UNIT_PARAM.get(unit)
    if not unit_param:
        raise BadRequestException(message='Неподдерживаемая единица измерения', error_code='UNIT_NOT_SUPPORTED')
    return unit_param


def _get_api_key() -> str:
    """Получает и валидирует API ключ OpenWeatherMap."""
    api_key = getattr(settings, 'OPENWEATHERMAP_API_KEY', '').strip()
    if not api_key:
        raise APIKeyInvalidException(message='API ключ OpenWeatherMap не настроен')
    return api_key


def _build_weather_request_params(city: str, unit: UnitType, api_key: str) -> Dict[str, str]:
    """Строит параметры запроса к OpenWeatherMap API."""
    unit_param = _get_unit_param(unit)
    return {
        'q': city,
        'appid': api_key,
        'units': unit_param,
        'lang': 'ru',
    }


def _execute_weather_request(url: str, params: Dict[str, str]) -> requests.Response:
    """Выполняет HTTP запрос к OpenWeatherMap API."""
    return requests.get(
        url,
        params=params,
        headers={'User-Agent': 'weather-service/1.0'},
        timeout=10,
    )


def _handle_weather_response(response: requests.Response) -> Dict[str, Any]:
    """Обрабатывает ответ от OpenWeatherMap API и проверяет ошибки."""
    if response.status_code == 404:
        raise BadRequestException(message='Город не найден', error_code='CITY_NOT_FOUND')
    
    if response.status_code == 401:
        raise APIKeyInvalidException(message='Неверный API ключ OpenWeatherMap')
    
    response.raise_for_status()
    data = response.json()
    
    # OpenWeatherMap может вернуть код ошибки в JSON даже при HTTP 200
    if data.get('cod') and str(data.get('cod')) != '200':
        error_message = data.get('message', 'Неизвестная ошибка')
        if '404' in str(data.get('cod')):
            raise BadRequestException(message='Город не найден', error_code='CITY_NOT_FOUND')
        raise BadRequestException(
            message=f'Ошибка API: {error_message}',
            error_code='WEATHER_API_ERROR'
        )
    
    return data


def _parse_weather_data(data: Dict[str, Any], city: str, unit: UnitType) -> Dict[str, Any]:
    """Парсит данные о погоде из ответа OpenWeatherMap API."""
    temperature = float(data['main']['temp'])
    description = data['weather'][0]['description'] if data.get('weather') else 'Нет описания'
    latitude = float(data['coord']['lat'])
    longitude = float(data['coord']['lon'])
    
    return {
        'temperature': temperature,
        'description': description,
        'raw': {
            'latitude': latitude,
            'longitude': longitude,
            'unit': unit,
            'city': data.get('name', city),
            'country': data.get('sys', {}).get('country', ''),
            'weather_main': data.get('weather', [{}])[0].get('main', ''),
            'weather_description': description,
            'temperature': temperature,
            'feels_like': data.get('main', {}).get('feels_like'),
            'humidity': data.get('main', {}).get('humidity'),
            'pressure': data.get('main', {}).get('pressure'),
        },
    }


def fetch_weather_external(city: str, unit: UnitType) -> Dict[str, Any]:
    """Получает данные о погоде из OpenWeatherMap API."""
    api_key = _get_api_key()
    url = getattr(settings, 'OPENWEATHERMAP_API_URL', 'https://api.openweathermap.org/data/2.5/weather')
    params = _build_weather_request_params(city, unit, api_key)
    response = _execute_weather_request(url, params)
    data = _handle_weather_response(response)
    return _parse_weather_data(data, city, unit)


def get_cached_weather(city: str, unit: UnitType) -> Optional[Dict[str, Any]]:
    key = _cache_key_for_city(city, unit)
    entry = cache.get(key)
    if not entry:
        return None
    cached_at: datetime = entry['cached_at']
    if (tz_now() - cached_at).total_seconds() > 300:
        return None
    return entry['data']


def set_cached_weather(city: str, unit: UnitType, data: Dict[str, Any]) -> None:
    key = _cache_key_for_city(city, unit)
    cache.set(key, {'cached_at': tz_now(), 'data': data}, timeout=300)


def paginate(qs: QuerySet, page: int, page_size: int):
    start = (page - 1) * page_size
    end = start + page_size
    return qs[start:end]

def clean_query_params(params: Mapping[str, Any]) -> Dict[str, Any]:
    cleaned: Dict[str, Any] = {}
    for key, value in params.items():
        if value == '':
            continue
        cleaned[key] = value
    return cleaned


def build_history_csv(qs: QuerySet) -> HttpResponse:
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="weather_history.csv"'

    def csv_escape(value: str) -> str:
        text = '' if value is None else str(value)
        needs_quotes = ',' in text or '"' in text or '\n' in text
        text = text.replace('"', '""')
        return f'"{text}"' if needs_quotes else text

    headers = ['id', 'city', 'unit', 'requested_at', 'served_from_cache', 'temperature', 'description']
    response.write(','.join(headers) + '\n')

    for item in qs.iterator():
        weather = item.weather_data or {}
        row = [
            str(item.id),
            csv_escape(item.city),
            str(item.unit),
            item.requested_at.isoformat(),
            'true' if item.served_from_cache else 'false',
            str(weather.get('temperature', '')),
            csv_escape(weather.get('description', '')),
        ]
        response.write(','.join(row) + '\n')

    return response
