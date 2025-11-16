from typing import Optional

from django.http import JsonResponse
from pydantic import ValidationError as PydanticValidationError
from rest_framework import status

from core.exceptions import APIException
from core.constans import DRF_EXCEPTION_MAPPING


def success_response(data: dict = None, message: str = None, status_code: int = status.HTTP_200_OK):
    """Формирует стандартизированный успешный ответ."""
    response_data = {
        'success': True
    }
    
    if message:
        response_data['message'] = message
    
    if data is not None:
        if isinstance(data, dict):
            response_data.update(data)
        else:
            response_data['data'] = data
    
    return JsonResponse(response_data, status=status_code)


def error_response(
    message: str,
    status_code: int = status.HTTP_400_BAD_REQUEST,
    error_code: Optional[str] = None,
    details: Optional[dict] = None,
    validation_errors: Optional[list] = None
) -> JsonResponse:
    """Формирует стандартизированный ответ с ошибкой."""
    response_data = {
        'status_code': status_code,
        'message': message,
        **({'error_code': error_code} if error_code else {}),
        **({'details': details} if details else {}),
        **({'validation_errors': validation_errors} if validation_errors else {}),
    }
    
    return JsonResponse(response_data, status=status_code)


def _handle_pydantic_validation_error(exception: PydanticValidationError) -> JsonResponse:
    """Обрабатывает ошибки валидации Pydantic."""
    validation_errors = []
    
    for error in exception.errors():
        field = '.'.join(str(loc) for loc in error.get('loc', []))
        msg = error.get('msg', 'Ошибка валидации')
        
        # Если это ValueError из валидатора - используем его текст
        if error.get('type') == 'value_error' and 'ctx' in error:
            msg = error['ctx'].get('error', msg)
        
        validation_errors.append({
            'field': field,
            'message': msg,
            'type': error.get('type', 'validation_error')
        })
    
    main_message = validation_errors[0]['message'] if validation_errors else 'Ошибка валидации данных'
    
    return error_response(
        message=main_message,
        status_code=status.HTTP_400_BAD_REQUEST,
        error_code='VALIDATION_ERROR',
        validation_errors=validation_errors
    )


def drf_exception_handler(exc, context):
    """Exception handler для Django REST Framework"""
    # Используем наш общий обработчик исключений
    request = context.get('request')
    return handle_exception(request, exc)


def handle_exception(request, exception=None) -> JsonResponse:
    """Общий обработчик всех исключений."""
    
    # Pydantic валидация (для схем запросов)
    if isinstance(exception, PydanticValidationError):
        return _handle_pydantic_validation_error(exception)
    
    # REST Framework исключения - конвертируем в наши
    exc_class = DRF_EXCEPTION_MAPPING.get(type(exception))
    if exc_class:
        exception = exc_class()
    
    # Кастомные API исключения (основной способ выброса ошибок)
    if isinstance(exception, APIException):
        return error_response(
            message=exception.message,
            status_code=exception.status_code,
            error_code=exception.error_code,
            details=exception.details if exception.details else None
        )
    
    # Все остальные ошибки (неожиданные ошибки сервера)
    return error_response(
        message=str(exception) if exception else 'Внутренняя ошибка сервера',
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_code='INTERNAL_SERVER_ERROR'
    )
