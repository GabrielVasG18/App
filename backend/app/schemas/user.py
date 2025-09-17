"""
Schemas Pydantic para Usuário
"""
from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    """Schema base para usuário"""
    email: EmailStr
    username: str
    full_name: str
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    
    @validator('username')
    def validate_username(cls, v):
        if len(v) < 3:
            raise ValueError('Username deve ter pelo menos 3 caracteres')
        if not v.isalnum():
            raise ValueError('Username deve conter apenas letras e números')
        return v.lower()
    
    @validator('full_name')
    def validate_full_name(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Nome completo deve ter pelo menos 2 caracteres')
        return v.strip()

class UserCreate(UserBase):
    """Schema para criação de usuário"""
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Senha deve ter pelo menos 6 caracteres')
        return v

class UserUpdate(BaseModel):
    """Schema para atualização de usuário"""
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: Optional[bool] = None
    
    @validator('username')
    def validate_username(cls, v):
        if v is not None:
            if len(v) < 3:
                raise ValueError('Username deve ter pelo menos 3 caracteres')
            if not v.isalnum():
                raise ValueError('Username deve conter apenas letras e números')
            return v.lower()
        return v

class UserResponse(UserBase):
    """Schema para resposta de usuário"""
    id: int
    is_active: bool
    is_verified: bool
    is_superuser: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    """Schema para login de usuário"""
    email: EmailStr
    password: str

class UserPasswordChange(BaseModel):
    """Schema para mudança de senha"""
    current_password: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 6:
            raise ValueError('Nova senha deve ter pelo menos 6 caracteres')
        return v

class Token(BaseModel):
    """Schema para token de acesso"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    """Schema para dados do token"""
    email: Optional[str] = None
    user_id: Optional[int] = None
