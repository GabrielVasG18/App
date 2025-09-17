"""
API da aplicação
"""
from .v1 import auth_router, users_router, products_router

__all__ = ["auth_router", "users_router", "products_router"]
