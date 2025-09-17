"""
Endpoints para Order (Pedido)
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.utils.database import get_db
from app.services.order_service import OrderService
from app.schemas.order import (
    OrderCreate, 
    OrderUpdate, 
    OrderResponse, 
    OrderListResponse,
    OrderStatsResponse,
    OrderStatus,
    PaymentStatus
)
from app.middleware.auth_middleware import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/orders", tags=["pedidos"])

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Criar novo pedido
    """
    order_service = OrderService(db)
    order = order_service.create_order(order_data, current_user.id)
    return order

@router.get("/", response_model=OrderListResponse)
async def get_orders(
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(10, ge=1, le=100, description="Itens por página"),
    status: Optional[OrderStatus] = Query(None, description="Filtrar por status"),
    payment_status: Optional[PaymentStatus] = Query(None, description="Filtrar por status de pagamento"),
    customer_id: Optional[int] = Query(None, description="Filtrar por cliente"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Listar pedidos do usuário
    """
    order_service = OrderService(db)
    
    skip = (page - 1) * per_page
    orders = order_service.get_orders(
        user_id=current_user.id,
        skip=skip,
        limit=per_page,
        status=status,
        payment_status=payment_status,
        customer_id=customer_id
    )
    
    total = order_service.get_orders_count(
        user_id=current_user.id,
        status=status,
        payment_status=payment_status,
        customer_id=customer_id
    )
    
    total_pages = (total + per_page - 1) // per_page
    
    return OrderListResponse(
        orders=orders,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=total_pages
    )

@router.get("/me/", response_model=OrderListResponse)
async def get_my_orders(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Listar todos os pedidos do usuário (sem paginação)
    """
    order_service = OrderService(db)
    orders = order_service.get_orders(
        user_id=current_user.id,
        skip=0,
        limit=1000  # Limite alto para pegar todos
    )
    
    total = len(orders)
    
    return OrderListResponse(
        orders=orders,
        total=total,
        page=1,
        per_page=total,
        total_pages=1
    )

@router.get("/stats/", response_model=OrderStatsResponse)
async def get_order_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Obter estatísticas de pedidos
    """
    order_service = OrderService(db)
    stats = order_service.get_order_stats(current_user.id)
    return stats

@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Obter pedido por ID
    """
    order_service = OrderService(db)
    order = order_service.get_order_by_id(order_id, current_user.id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido não encontrado"
        )
    
    return order

@router.put("/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: int,
    order_data: OrderUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Atualizar pedido
    """
    order_service = OrderService(db)
    order = order_service.update_order(order_id, order_data, current_user.id)
    return order

@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(
    order_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Deletar pedido
    """
    order_service = OrderService(db)
    order_service.delete_order(order_id, current_user.id)
