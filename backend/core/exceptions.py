from rest_framework import status


class APIException(Exception):
    """Базовый класс для всех API исключений"""
    
    def __init__(
        self, 
        message: str, 
        status_code: int = status.HTTP_400_BAD_REQUEST, 
        details: dict = None,
        error_code: str = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        self.error_code = error_code
        super().__init__(self.message)


class BadRequestException(APIException):
    """Исключение для ошибок неверного запроса (400)"""
    
    def __init__(self, message: str, error_code: str = 'BAD_REQUEST', details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=error_code,
            details=details
        )


class UnauthorizedException(APIException):
    """Исключение для ошибок аутентификации (401)"""
    
    def __init__(self, message: str, error_code: str = 'UNAUTHORIZED', details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=error_code,
            details=details
        )


class ForbiddenException(APIException):
    """Исключение для ошибок доступа (403)"""
    
    def __init__(self, message: str, error_code: str = 'FORBIDDEN', details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code=error_code,
            details=details
        )


class NotFoundException(APIException):
    """Исключение для ошибок "не найдено" (404)"""
    
    def __init__(self, message: str, error_code: str = 'NOT_FOUND', details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=error_code,
            details=details
        )


class ConflictException(APIException):
    """Исключение для конфликтов (409)"""
    
    def __init__(self, message: str, error_code: str = 'CONFLICT', details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_409_CONFLICT,
            error_code=error_code,
            details=details
        )


class ValidationException(APIException):
    """Исключение для ошибок валидации (422)"""
    
    def __init__(self, message: str, error_code: str = 'VALIDATION_ERROR', details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code=error_code,
            details=details
        )


class RateLimitExceededException(APIException):
    """Исключение для превышения лимитов (429)"""
    
    def __init__(self, message: str = 'Превышен лимит запросов. Повторите попытку позже.', details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            error_code='RATE_LIMIT_EXCEEDED',
            details=details
        )


# REST Framework исключения
class NotAuthenticatedException(UnauthorizedException):
    """Исключение для отсутствия аутентификации"""
    
    def __init__(self, message: str = 'Требуется аутентификация', details: dict = None):
        super().__init__(
            message=message,
            error_code='NOT_AUTHENTICATED',
            details=details
        )

class AuthenticationFailedException(UnauthorizedException):
    """Исключение для ошибки аутентификации"""
    
    def __init__(self, message: str = 'Ошибка аутентификации', details: dict = None):
        super().__init__(
            message=message, 
            error_code='AUTHENTICATION_FAILED', 
            details=details
        )


class PermissionDeniedException(ForbiddenException):
    """Исключение для недостаточных прав"""
    
    def __init__(self, message: str = 'Недостаточно прав для выполнения операции', details: dict = None):
        super().__init__(
            message=message, 
            error_code='PERMISSION_DENIED', 
            details=details
        )


class APIKeyInvalidException(UnauthorizedException):
    """Исключение для неверного API ключа"""
    
    def __init__(self, message: str = 'Неверный API ключ', details: dict = None):
        super().__init__(
            message=message,
            error_code='API_KEY_INVALID',
            details=details
        )


