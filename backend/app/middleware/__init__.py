"""
Middleware da aplicação
"""
from .auth_middleware import (
    get_current_user,
    get_current_active_user,
    get_current_verified_user,
    get_current_superuser,
    get_optional_current_user,
    require_permission,
    can_access_user_data,
    can_modify_user
)

__all__ = [
    "get_current_user",
    "get_current_active_user", 
    "get_current_verified_user",
    "get_current_superuser",
    "get_optional_current_user",
    "require_permission",
    "can_access_user_data",
    "can_modify_user"
]
