"""
Serviço de negócio para Usuário
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.utils.security import get_password_hash, verify_password

class UserService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_user(self, user_data: UserCreate) -> User:
        """
        Criar novo usuário
        """
        # Verificar se email já existe
        if self.get_user_by_email(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email já está em uso"
            )
        
        # Verificar se username já existe
        if self.get_user_by_username(user_data.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username já está em uso"
            )
        
        # Criar usuário
        hashed_password = get_password_hash(user_data.password)
        db_user = User(
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
            phone=user_data.phone,
            avatar_url=user_data.avatar_url
        )
        
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        
        return db_user
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Buscar usuário por ID
        """
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Buscar usuário por email
        """
        return self.db.query(User).filter(User.email == email).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Buscar usuário por username
        """
        return self.db.query(User).filter(User.username == username).first()
    
    def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Listar usuários com paginação
        """
        return self.db.query(User).offset(skip).limit(limit).all()
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        """
        Atualizar usuário
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return None
        
        # Verificar se email já existe (se estiver sendo alterado)
        if user_data.email and user_data.email != db_user.email:
            existing_user = self.get_user_by_email(user_data.email)
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email já está em uso"
                )
        
        # Verificar se username já existe (se estiver sendo alterado)
        if user_data.username and user_data.username != db_user.username:
            existing_user = self.get_user_by_username(user_data.username)
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username já está em uso"
                )
        
        # Atualizar campos
        update_data = user_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)
        
        self.db.commit()
        self.db.refresh(db_user)
        
        return db_user
    
    def delete_user(self, user_id: int) -> bool:
        """
        Deletar usuário (soft delete - marcar como inativo)
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return False
        
        db_user.is_active = False
        self.db.commit()
        
        return True
    
    def change_password(self, user_id: int, current_password: str, new_password: str) -> bool:
        """
        Alterar senha do usuário
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return False
        
        # Verificar senha atual
        if not verify_password(current_password, db_user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Senha atual incorreta"
            )
        
        # Atualizar senha
        db_user.hashed_password = get_password_hash(new_password)
        self.db.commit()
        
        return True
    
    def verify_user(self, user_id: int) -> bool:
        """
        Verificar usuário (marcar como verificado)
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return False
        
        db_user.is_verified = True
        self.db.commit()
        
        return True
    
    def search_users(self, query: str, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Buscar usuários por nome, email ou username
        """
        search_filter = or_(
            User.full_name.ilike(f"%{query}%"),
            User.email.ilike(f"%{query}%"),
            User.username.ilike(f"%{query}%")
        )
        
        return self.db.query(User).filter(search_filter).offset(skip).limit(limit).all()
    
    def get_user_stats(self, user_id: int) -> dict:
        """
        Obter estatísticas do usuário
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return {}
        
        return {
            "user_id": user_id,
            "total_products": len(db_user.products),
            "active_products": len([p for p in db_user.products if p.is_active]),
            "featured_products": len([p for p in db_user.products if p.is_featured]),
            "account_created": db_user.created_at,
            "last_login": db_user.last_login,
            "is_verified": db_user.is_verified
        }
