"""
Endpoints de produtos
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.services.user_service import UserService
from app.schemas.product import (
    ProductCreate, ProductUpdate, ProductResponse, 
    ProductListResponse, ProductSearch
)
from app.middleware.auth_middleware import (
    get_current_active_user,
    get_optional_current_user
)
from app.models.user import User
from app.models.product import Product

router = APIRouter(prefix="/products", tags=["produtos"])

@router.get("/", response_model=ProductListResponse)
async def get_products(
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(10, ge=1, le=100, description="Produtos por página"),
    category: str = Query(None, description="Filtrar por categoria"),
    is_featured: bool = Query(None, description="Filtrar produtos em destaque"),
    search: str = Query(None, description="Termo de busca"),
    db: Session = Depends(get_db)
):
    """
    Listar produtos com filtros e paginação
    """
    skip = (page - 1) * per_page
    
    # Query base
    query = db.query(Product).filter(Product.is_active == True)
    
    # Aplicar filtros
    if category:
        query = query.filter(Product.category == category)
    
    if is_featured is not None:
        query = query.filter(Product.is_featured == is_featured)
    
    if search:
        query = query.filter(
            Product.name.ilike(f"%{search}%") |
            Product.description.ilike(f"%{search}%")
        )
    
    # Contar total
    total = query.count()
    
    # Aplicar paginação
    products = query.offset(skip).limit(per_page).all()
    
    # Calcular total de páginas
    total_pages = (total + per_page - 1) // per_page
    
    return ProductListResponse(
        products=products,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=total_pages
    )

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    """
    Obter produto por ID
    """
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.is_active == True
    ).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado"
        )
    
    return product

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Criar novo produto
    """
    product = Product(
        **product_data.dict(),
        user_id=current_user.id
    )
    
    db.add(product)
    db.commit()
    db.refresh(product)
    
    return product

@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Atualizar produto
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado"
        )
    
    # Verificar se o usuário é o dono do produto ou superusuário
    if product.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado. Você só pode editar seus próprios produtos."
        )
    
    # Atualizar campos
    update_data = product_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)
    
    db.commit()
    db.refresh(product)
    
    return product

@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Deletar produto (soft delete)
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado"
        )
    
    # Verificar se o usuário é o dono do produto ou superusuário
    if product.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado. Você só pode deletar seus próprios produtos."
        )
    
    # Soft delete - marcar como inativo
    product.is_active = False
    db.commit()
    
    return {"message": "Produto deletado com sucesso"}

@router.get("/user/{user_id}", response_model=List[ProductResponse])
async def get_user_products(
    user_id: int,
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(10, ge=1, le=100, description="Produtos por página"),
    current_user: User = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    """
    Obter produtos de um usuário específico
    """
    skip = (page - 1) * per_page
    
    # Query para produtos do usuário
    query = db.query(Product).filter(
        Product.user_id == user_id,
        Product.is_active == True
    )
    
    # Se não for o próprio usuário, não mostrar produtos inativos
    if not current_user or current_user.id != user_id:
        query = query.filter(Product.is_active == True)
    
    products = query.offset(skip).limit(per_page).all()
    
    return products

@router.get("/me/", response_model=List[ProductResponse])
async def get_my_products(
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(10, ge=1, le=100, description="Produtos por página"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Obter produtos do usuário atual
    """
    skip = (page - 1) * per_page
    
    products = db.query(Product).filter(
        Product.user_id == current_user.id
    ).offset(skip).limit(per_page).all()
    
    return products

@router.get("/categories/", response_model=List[str])
async def get_categories(
    db: Session = Depends(get_db)
):
    """
    Obter lista de categorias disponíveis
    """
    categories = db.query(Product.category).filter(
        Product.is_active == True,
        Product.category.isnot(None)
    ).distinct().all()
    
    return [cat[0] for cat in categories if cat[0]]

@router.post("/{product_id}/feature")
async def toggle_feature_product(
    product_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Alternar produto em destaque (apenas superusuários)
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas superusuários podem alterar produtos em destaque"
        )
    
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado"
        )
    
    product.is_featured = not product.is_featured
    db.commit()
    
    return {
        "message": f"Produto {'destacado' if product.is_featured else 'removido do destaque'} com sucesso",
        "is_featured": product.is_featured
    }
