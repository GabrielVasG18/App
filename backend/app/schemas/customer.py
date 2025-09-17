"""
Schemas Pydantic para Customer (Cliente)
"""
from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime

class CustomerBase(BaseModel):
    """Schema base para cliente"""
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    document: Optional[str] = None  # CPF/CNPJ
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None  # UF
    zip_code: Optional[str] = None  # CEP
    notes: Optional[str] = None
    is_active: bool = True
    
    @validator('name')
    def validate_name(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Nome deve ter pelo menos 2 caracteres')
        return v.strip()
    
    @validator('phone')
    def validate_phone(cls, v):
        if v is not None and len(v.strip()) > 0:
            # Remove caracteres não numéricos
            phone_digits = ''.join(filter(str.isdigit, v))
            if len(phone_digits) < 10:
                raise ValueError('Telefone deve ter pelo menos 10 dígitos')
        return v
    
    @validator('state')
    def validate_state(cls, v):
        if v is not None and len(v.strip()) > 0:
            if len(v.strip()) != 2:
                raise ValueError('Estado deve ter exatamente 2 caracteres (UF)')
            return v.strip().upper()
        return v

class CustomerCreate(CustomerBase):
    """Schema para criação de cliente"""
    pass

class CustomerUpdate(BaseModel):
    """Schema para atualização de cliente"""
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    document: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None
    
    @validator('name')
    def validate_name(cls, v):
        if v is not None:
            if len(v.strip()) < 2:
                raise ValueError('Nome deve ter pelo menos 2 caracteres')
            return v.strip()
        return v
    
    @validator('phone')
    def validate_phone(cls, v):
        if v is not None and len(v.strip()) > 0:
            phone_digits = ''.join(filter(str.isdigit, v))
            if len(phone_digits) < 10:
                raise ValueError('Telefone deve ter pelo menos 10 dígitos')
        return v
    
    @validator('state')
    def validate_state(cls, v):
        if v is not None and len(v.strip()) > 0:
            if len(v.strip()) != 2:
                raise ValueError('Estado deve ter exatamente 2 caracteres (UF)')
            return v.strip().upper()
        return v

class CustomerResponse(CustomerBase):
    """Schema para resposta de cliente"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class CustomerListResponse(BaseModel):
    """Schema para lista de clientes"""
    customers: List[CustomerResponse]
    total: int
    page: int
    per_page: int
    total_pages: int
