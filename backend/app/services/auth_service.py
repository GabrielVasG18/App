"""
Serviço de autenticação
"""
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.user import UserLogin, Token
from app.services.user_service import UserService
from app.utils.security import (
    verify_password, create_access_token, create_token_data,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_service = UserService(db)
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Autenticar usuário com email e senha
        """
        user = self.user_service.get_user_by_email(email)
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Usuário inativo"
            )
        
        return user
    
    def login(self, login_data: UserLogin) -> dict:
        """
        Fazer login do usuário
        """
        user = self.authenticate_user(login_data.email, login_data.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email ou senha incorretos",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Atualizar último login
        user.last_login = datetime.utcnow()
        self.db.commit()
        
        # Criar token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        token_data = create_token_data(user.id, user.email)
        access_token = create_access_token(
            data=token_data, 
            expires_delta=access_token_expires
        )
        
        # Retornar token e dados do usuário
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "full_name": user.full_name,
                "phone": user.phone,
                "avatar_url": user.avatar_url,
                "is_active": user.is_active,
                "is_verified": user.is_verified,
                "is_superuser": user.is_superuser,
                "created_at": user.created_at,
                "updated_at": user.updated_at,
                "last_login": user.last_login
            }
        }
    
    def register(self, user_data) -> User:
        """
        Registrar novo usuário
        """
        return self.user_service.create_user(user_data)
    
    def get_current_user(self, token: str) -> User:
        """
        Obter usuário atual a partir do token
        """
        from app.utils.security import verify_token
        
        try:
            payload = verify_token(token)
            user_id: int = payload.get("user_id")
            email: str = payload.get("email")
            
            if user_id is None or email is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token inválido",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            user = self.user_service.get_user_by_id(user_id)
            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Usuário não encontrado",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Usuário inativo"
                )
            
            return user
            
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    def refresh_token(self, token: str) -> Token:
        """
        Renovar token de acesso
        """
        user = self.get_current_user(token)
        
        # Criar novo token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        token_data = create_token_data(user.id, user.email)
        access_token = create_access_token(
            data=token_data, 
            expires_delta=access_token_expires
        )
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
    
    def logout(self, user_id: int) -> bool:
        """
        Fazer logout do usuário (invalidar token)
        """
        # Em uma implementação mais robusta, você manteria uma lista de tokens inválidos
        # Por enquanto, apenas retornamos True
        return True
    
    def verify_user_email(self, user_id: int) -> bool:
        """
        Verificar email do usuário
        """
        return self.user_service.verify_user(user_id)
    
    def is_superuser(self, user: User) -> bool:
        """
        Verificar se usuário é superusuário
        """
        return user.is_superuser
    
    def can_access_user_data(self, current_user: User, target_user_id: int) -> bool:
        """
        Verificar se usuário pode acessar dados de outro usuário
        """
        return current_user.id == target_user_id or current_user.is_superuser
    
    def can_modify_user(self, current_user: User, target_user_id: int) -> bool:
        """
        Verificar se usuário pode modificar outro usuário
        """
        return current_user.id == target_user_id or current_user.is_superuser
