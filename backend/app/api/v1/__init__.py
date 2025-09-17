"""
API v1 - Endpoints da aplicação
"""
from .auth import router as auth_router
from .users import router as users_router
from .products import router as products_router
from .categories import router as categories_router
from .customers import router as customers_router
from .orders import router as orders_router

__all__ = [
    "auth_router", 
    "users_router", 
    "products_router", 
    "categories_router",
    "customers_router",
    "orders_router"
]
