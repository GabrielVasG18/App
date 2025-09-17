"""
Endpoints para Customer (Cliente)
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.utils.database import get_db
from app.services.customer_service import CustomerService
from app.schemas.customer import (
    CustomerCreate, 
    CustomerUpdate, 
    CustomerResponse, 
    CustomerListResponse
)
from app.middleware.auth_middleware import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/customers", tags=["clientes"])

@router.post("/", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
async def create_customer(
    customer_data: CustomerCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Criar novo cliente
    """
    customer_service = CustomerService(db)
    customer = customer_service.create_customer(customer_data, current_user.id)
    return customer

@router.get("/", response_model=CustomerListResponse)
async def get_customers(
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(10, ge=1, le=100, description="Itens por página"),
    search: Optional[str] = Query(None, description="Termo de busca"),
    is_active: Optional[bool] = Query(None, description="Filtrar por status ativo"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Listar clientes do usuário
    """
    customer_service = CustomerService(db)
    
    skip = (page - 1) * per_page
    customers = customer_service.get_customers(
        user_id=current_user.id,
        skip=skip,
        limit=per_page,
        search=search,
        is_active=is_active
    )
    
    total = customer_service.get_customers_count(
        user_id=current_user.id,
        search=search,
        is_active=is_active
    )
    
    total_pages = (total + per_page - 1) // per_page
    
    return CustomerListResponse(
        customers=customers,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=total_pages
    )

@router.get("/me/", response_model=CustomerListResponse)
async def get_my_customers(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Listar todos os clientes do usuário (sem paginação)
    """
    customer_service = CustomerService(db)
    customers = customer_service.get_customers(
        user_id=current_user.id,
        skip=0,
        limit=1000  # Limite alto para pegar todos
    )
    
    total = len(customers)
    
    return CustomerListResponse(
        customers=customers,
        total=total,
        page=1,
        per_page=total,
        total_pages=1
    )

@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Obter cliente por ID
    """
    customer_service = CustomerService(db)
    customer = customer_service.get_customer_by_id(customer_id, current_user.id)
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado"
        )
    
    return customer

@router.put("/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Atualizar cliente
    """
    customer_service = CustomerService(db)
    customer = customer_service.update_customer(customer_id, customer_data, current_user.id)
    return customer

@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_customer(
    customer_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Deletar cliente
    """
    customer_service = CustomerService(db)
    customer_service.delete_customer(customer_id, current_user.id)
