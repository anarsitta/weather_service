from django.utils.deprecation import MiddlewareMixin

from core.utils import handle_exception


class APIExceptionMiddleware(MiddlewareMixin):
    """Middleware для обработки API исключений"""
    
    def process_exception(self, request, exception):
        return handle_exception(request, exception)
