from core.exceptions import (
    NotAuthenticatedException,
    AuthenticationFailedException,
    PermissionDeniedException,
)
from rest_framework.exceptions import (
    AuthenticationFailed,
    NotAuthenticated,
    PermissionDenied,
)

# Маппинг DRF исключений на наши кастомные
DRF_EXCEPTION_MAPPING = {
    NotAuthenticated: NotAuthenticatedException,
    AuthenticationFailed: AuthenticationFailedException,
    PermissionDenied: PermissionDeniedException,
}
