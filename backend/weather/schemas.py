from datetime import datetime
from typing import Literal, Dict, Any, List, Optional

from pydantic import BaseModel, Field, field_validator

UnitType = Literal['C', 'F']


class WeatherRequestSchema(BaseModel):
    city: str = Field(..., min_length=1, max_length=200, description='Название города')
    unit: UnitType = Field('C', description='Единицы измерения температуры: C или F')

    @field_validator('city')
    @classmethod
    def normalize_city(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError('Название города не может быть пустым')
        return normalized


class WeatherDataSchema(BaseModel):
    temperature: float = Field(..., description='Текущая температура')
    description: str = Field(..., description='Краткое описание погоды')
    raw: Dict[str, Any] = Field(..., description='Сырые данные провайдера')


class WeatherResponseSchema(BaseModel):
    city: str
    unit: UnitType
    requested_at: datetime
    served_from_cache: bool
    weather: WeatherDataSchema


class HistoryItemSchema(BaseModel):
    id: int
    city: str
    unit: UnitType
    requested_at: datetime
    served_from_cache: bool
    weather: WeatherDataSchema


class HistoryResponseSchema(BaseModel):
    count: int
    page: int
    page_size: int
    results: List[HistoryItemSchema]


class HistoryQuerySchema(BaseModel):
    page: int = Field(1, ge=1)
    page_size: int = Field(10, ge=1, le=100)
    city: Optional[str] = Field(None, description='Фильтр по подстроке города (без учета регистра)')
    date_from: Optional[datetime] = Field(None, description='Дата/время')
    date_to: Optional[datetime] = Field(None, description='Дата/время')


__all__ = [
    'UnitType',
    'WeatherRequestSchema',
    'WeatherDataSchema',
    'WeatherResponseSchema',
    'HistoryItemSchema',
    'HistoryResponseSchema',
    'HistoryQuerySchema',
]

