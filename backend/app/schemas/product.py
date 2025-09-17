"""
Schemas Pydantic para Produto
"""
from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime

class ProductBase(BaseModel):
    """Schema base para produto"""
    name: str
    description: Optional[str] = None
    price: float
    currency: str = "BRL"
    category: Optional[str] = None
    tags: Optional[str] = None
    image_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    stock_quantity: int = 0
    is_featured: bool = False
    
    @validator('name')
    def validate_name(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Nome do produto deve ter pelo menos 2 caracteres')
        return v.strip()
    
    @validator('price')
    def validate_price(cls, v):
        if v < 0:
            raise ValueError('Preço não pode ser negativo')
        return v
    
    @validator('stock_quantity')
    def validate_stock(cls, v):
        if v < 0:
            raise ValueError('Quantidade em estoque não pode ser negativa')
        return v

class ProductCreate(ProductBase):
    """Schema para criação de produto"""
    pass

class ProductUpdate(BaseModel):
    """Schema para atualização de produto"""
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[str] = None
    image_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    stock_quantity: Optional[int] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None
    
    @validator('name')
    def validate_name(cls, v):
        if v is not None:
            if len(v.strip()) < 2:
                raise ValueError('Nome do produto deve ter pelo menos 2 caracteres')
            return v.strip()
        return v
    
    @validator('price')
    def validate_price(cls, v):
        if v is not None and v < 0:
            raise ValueError('Preço não pode ser negativo')
        return v
    
    @validator('stock_quantity')
    def validate_stock(cls, v):
        if v is not None and v < 0:
            raise ValueError('Quantidade em estoque não pode ser negativa')
        return v

class ProductResponse(ProductBase):
    """Schema para resposta de produto"""
    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ProductListResponse(BaseModel):
    """Schema para lista de produtos"""
    products: List[ProductResponse]
    total: int
    page: int
    per_page: int
    total_pages: int

class ProductSearch(BaseModel):
    """Schema para busca de produtos"""
    query: Optional[str] = None
    category: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = True
    page: int = 1
    per_page: int = 10
    
    @validator('per_page')
    def validate_per_page(cls, v):
        if v < 1 or v > 100:
            raise ValueError('per_page deve estar entre 1 e 100')
        return v
    
    @validator('page')
    def validate_page(cls, v):
        if v < 1:
            raise ValueError('page deve ser maior que 0')
        return v
