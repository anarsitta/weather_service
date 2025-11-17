from typing import List

from rest_framework.views import APIView
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiResponse
from weather.models import WeatherQuery
from django.db.models import Q
from weather.schemas import (
    WeatherRequestSchema,
    WeatherDataSchema,
    WeatherResponseSchema,
    HistoryItemSchema,
    HistoryResponseSchema,
    HistoryQuerySchema,
    UnitType,
)
from weather.utils import (
    get_client_ip,
    rate_limit_check,
    get_cached_weather,
    set_cached_weather,
    fetch_weather_external,
    paginate,
    clean_query_params,
    build_history_csv,
)


class WeatherFetchView(APIView):
    @extend_schema(
        request=WeatherRequestSchema,
        responses={
            200: OpenApiResponse(response=WeatherResponseSchema, description='Успешный ответ'),
            400: OpenApiResponse(description='Ошибка валидации или запроса'),
            429: OpenApiResponse(description='Превышен лимит запросов'),
        },
        summary='Получить текущую погоду по городу',
        tags=['weather'],
    )
    def post(self, request: DRFRequest) -> DRFResponse:
        payload = WeatherRequestSchema(**request.data)
        city = payload.city
        unit = payload.unit

        client_ip = get_client_ip(request)
        rate_limit_check(client_ip, limit=30, per_seconds=60)

        served_from_cache = False
        weather = get_cached_weather(city, unit)
        if weather is None:
            weather = fetch_weather_external(city, unit)
            set_cached_weather(city, unit, weather)
        else:
            served_from_cache = True

        record = WeatherQuery.objects.create(
            city=city,
            unit=unit,
            weather_data=weather,
            served_from_cache=served_from_cache,
            client_ip=client_ip,
        )

        response_body = WeatherResponseSchema(
            city=record.city,
            unit=record.unit,
            requested_at=record.requested_at,
            served_from_cache=record.served_from_cache,
            weather=WeatherDataSchema(**weather),
        ).model_dump()

        return DRFResponse(response_body, status=status.HTTP_200_OK)


class WeatherHistoryView(APIView):
    @extend_schema(
        parameters=[HistoryQuerySchema],
        responses={200: HistoryResponseSchema},
        summary='История запросов погоды с фильтрами и пагинацией',
        tags=['weather'],
    )
    def get(self, request: DRFRequest) -> DRFResponse:
        query_schema = HistoryQuerySchema(**clean_query_params(request.query_params))
        qs = WeatherQuery.objects.all()

        criteria = Q()
        if query_schema.city:
            criteria &= Q(city__icontains=query_schema.city.strip())
        if query_schema.date_from:
            criteria &= Q(requested_at__gte=query_schema.date_from)
        if query_schema.date_to:
            criteria &= Q(requested_at__lte=query_schema.date_to)

        if criteria:
            qs = qs.filter(criteria)
        else:
            qs = qs.filter(client_ip=get_client_ip(request))

        total = qs.count()
        page = query_schema.page
        page_size = query_schema.page_size
        items = paginate(qs, page, page_size)

        results: List[HistoryItemSchema] = []
        for item in items:
            results.append(
                HistoryItemSchema(
                    id=item.id,
                    city=item.city,
                    unit=item.unit, 
                    requested_at=item.requested_at,
                    served_from_cache=item.served_from_cache,
                    weather=WeatherDataSchema(**item.weather_data),
                )
            )

        body = HistoryResponseSchema(
            count=total,
            page=page,
            page_size=page_size,
            results=[r.model_dump() for r in results],
        ).model_dump()

        return DRFResponse(body, status=status.HTTP_200_OK)


class WeatherHistoryExportView(APIView):
    @extend_schema(
        parameters=[HistoryQuerySchema],
        responses={200: OpenApiResponse(description='CSV export')},
        summary='Экспорт истории запросов в CSV',
        tags=['weather'],
    )
    def get(self, request: DRFRequest):
        query_schema = HistoryQuerySchema(**clean_query_params(request.query_params))
        qs = WeatherQuery.objects.all()

        criteria = Q()
        if query_schema.city:
            criteria &= Q(city__icontains=query_schema.city.strip())
        if query_schema.date_from:
            criteria &= Q(requested_at__gte=query_schema.date_from)
        if query_schema.date_to:
            criteria &= Q(requested_at__lte=query_schema.date_to)

        if criteria:
            qs = qs.filter(criteria)
        else:
            qs = qs.filter(client_ip=get_client_ip(request))

        return build_history_csv(qs)


class WeatherHistoryClearView(APIView):
    @extend_schema(
        parameters=[HistoryQuerySchema],
        responses={
            200: OpenApiResponse(description='История успешно очищена'),
        },
        summary='Очистить историю запросов погоды',
        tags=['weather'],
    )
    def delete(self, request: DRFRequest) -> DRFResponse:
        query_schema = HistoryQuerySchema(**clean_query_params(request.query_params))
        qs = WeatherQuery.objects.all()

        criteria = Q()
        if query_schema.city:
            criteria &= Q(city__icontains=query_schema.city.strip())
        if query_schema.date_from:
            criteria &= Q(requested_at__gte=query_schema.date_from)
        if query_schema.date_to:
            criteria &= Q(requested_at__lte=query_schema.date_to)

        if criteria:
            qs = qs.filter(criteria)
        else:
            qs = qs.filter(client_ip=get_client_ip(request))

        deleted_count, _ = qs.delete()

        return DRFResponse(
            {'deleted': deleted_count},
            status=status.HTTP_200_OK,
        )
