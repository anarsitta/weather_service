from datetime import datetime
from typing import Optional, Dict, Any
from urllib.parse import urlencode
import json
import requests
import openmeteo_requests

from django.core.cache import cache
from django.db.models import QuerySet
from django.utils.timezone import now as tz_now
from rest_framework.request import Request as DRFRequest
from rest_framework import status
from django.http import HttpResponse
from typing import Mapping

from core.exceptions import BadRequestException, RateLimitExceededException
from weather.schemas import UnitType
from weather.constants import TEMPERATURE_UNIT_PARAM

# Open-Meteo client (thread-safe)
openmeteo_client = openmeteo_requests.Client()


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


def geocode_city(city: str) -> tuple[float, float]:
    r = requests.get(
        'https://geocoding-api.open-meteo.com/v1/search',
        params={'name': city, 'count': 1, 'language': 'en'},
        headers={'User-Agent': 'weather-service/1.0'},
        timeout=10,
    )
    r.raise_for_status()
    results = (r.json().get('results') or [])
    if not results:
        raise BadRequestException(message='Город не найден', error_code='CITY_NOT_FOUND')
    first = results[0]
    return float(first['latitude']), float(first['longitude'])


def fetch_current_temperature(latitude: float, longitude: float, unit: UnitType) -> float:
    unit_param = _get_unit_param(unit)
    responses = openmeteo_client.weather_api(
        'https://api.open-meteo.com/v1/forecast',
        params={
            'latitude': latitude,
            'longitude': longitude,
            'current': ['temperature_2m'],
            'temperature_unit': unit_param,
        },
    )
    if not responses:
        raise BadRequestException(message='Не удалось получить погоду', error_code='WEATHER_UNAVAILABLE')
    current = responses[0].Current()
    return float(current.Variables(0).Value())


def fetch_weather_external(city: str, unit: UnitType) -> Dict[str, Any]:
    latitude, longitude = geocode_city(city)
    temperature = fetch_current_temperature(latitude, longitude, unit)
    return {
        'temperature': temperature,
        'description': 'Current temperature',
        'raw': {
            'latitude': latitude,
            'longitude': longitude,
            'unit': unit,
            'current': {'temperature_2m': temperature},
        },
    }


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
