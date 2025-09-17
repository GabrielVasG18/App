"""
Endpoints de categorias
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.schemas.category import (
    CategoryCreate, CategoryUpdate, CategoryResponse, 
    CategoryListResponse
)
from app.middleware.auth_middleware import (
    get_current_active_user,
    get_current_superuser
)
from app.models.user import User
from app.models.category import Category

router = APIRouter(prefix="/categories", tags=["categorias"])

@router.get("/", response_model=CategoryListResponse)
async def get_categories(
    page: int = Query(1, ge=1, description="Número da página"),
    per_page: int = Query(10, ge=1, le=100, description="Categorias por página"),
    search: str = Query(None, description="Termo de busca"),
    db: Session = Depends(get_db)
):
    """
    Listar categorias com filtros e paginação
    """
    skip = (page - 1) * per_page
    
    # Query base
    query = db.query(Category).filter(Category.is_active == True)
    
    # Aplicar filtros
    if search:
        query = query.filter(
            Category.name.ilike(f"%{search}%") |
            Category.description.ilike(f"%{search}%")
        )
    
    # Contar total
    total = query.count()
    
    # Aplicar paginação
    categories = query.offset(skip).limit(per_page).all()
    
    # Calcular total de páginas
    total_pages = (total + per_page - 1) // per_page
    
    return CategoryListResponse(
        categories=categories,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=total_pages
    )

@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    """
    Obter categoria por ID
    """
    category = db.query(Category).filter(
        Category.id == category_id,
        Category.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria não encontrada"
        )
    
    return category

@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Criar nova categoria
    """
    # Verificar se já existe uma categoria com o mesmo nome
    existing_category = db.query(Category).filter(
        Category.name == category_data.name,
        Category.is_active == True
    ).first()
    
    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe uma categoria com este nome"
        )
    
    category = Category(
        **category_data.dict(),
        user_id=current_user.id
    )
    
    db.add(category)
    db.commit()
    db.refresh(category)
    
    return category

@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Atualizar categoria
    """
    category = db.query(Category).filter(
        Category.id == category_id,
        Category.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria não encontrada"
        )
    
    # Verificar se o usuário pode editar esta categoria
    if category.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para editar esta categoria"
        )
    
    # Verificar se o novo nome já existe (se estiver sendo alterado)
    if category_data.name and category_data.name != category.name:
        existing_category = db.query(Category).filter(
            Category.name == category_data.name,
            Category.is_active == True,
            Category.id != category_id
        ).first()
        
        if existing_category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Já existe uma categoria com este nome"
            )
    
    # Atualizar campos
    update_data = category_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(category, field, value)
    
    db.commit()
    db.refresh(category)
    
    return category

@router.delete("/{category_id}")
async def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Deletar categoria (soft delete)
    """
    category = db.query(Category).filter(
        Category.id == category_id,
        Category.is_active == True
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria não encontrada"
        )
    
    # Verificar se o usuário pode deletar esta categoria
    if category.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para deletar esta categoria"
        )
    
    # Soft delete
    category.is_active = False
    db.commit()
    
    return {"message": "Categoria deletada com sucesso"}

@router.get("/me/", response_model=List[CategoryResponse])
async def get_my_categories(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Obter categorias do usuário logado com contagem de produtos
    """
    from app.models.product import Product
    from sqlalchemy import func
    
    # Query com contagem de produtos usando left join
    categories_with_count = db.query(
        Category,
        func.coalesce(func.count(Product.id), 0).label('product_count')
    ).outerjoin(
        Product, 
        (Product.category_id == Category.id) & (Product.is_active == True)
    ).filter(
        Category.user_id == current_user.id,
        Category.is_active == True
    ).group_by(Category.id).all()
    
    # Converter para o formato esperado
    result = []
    for category, count in categories_with_count:
        category_dict = category.to_dict()
        category_dict['product_count'] = count
        result.append(category_dict)
    
    return result
