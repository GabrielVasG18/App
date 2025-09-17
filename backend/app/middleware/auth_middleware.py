"""
Middleware de autenticação
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.services.auth_service import AuthService
from app.models.user import User

# Esquema de autenticação Bearer
security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency para obter usuário atual autenticado
    """
    auth_service = AuthService(db)
    return auth_service.get_current_user(credentials.credentials)

def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency para obter usuário ativo atual
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário inativo"
        )
    return current_user

def get_current_verified_user(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Dependency para obter usuário verificado atual
    """
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário não verificado"
        )
    return current_user

def get_current_superuser(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Dependency para obter superusuário atual
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado. Apenas superusuários podem acessar este recurso."
        )
    return current_user

def get_optional_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User | None:
    """
    Dependency opcional para obter usuário atual (não obrigatório)
    """
    try:
        auth_service = AuthService(db)
        return auth_service.get_current_user(credentials.credentials)
    except HTTPException:
        return None

def require_permission(permission: str):
    """
    Decorator para verificar permissões específicas
    """
    def permission_checker(current_user: User = Depends(get_current_active_user)):
        # Aqui você pode implementar um sistema de permissões mais complexo
        # Por enquanto, apenas verificamos se é superusuário
        if not current_user.is_superuser:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acesso negado. Permissão necessária: {permission}"
            )
        return current_user
    
    return permission_checker

def can_access_user_data(
    target_user_id: int,
    current_user: User = Depends(get_current_active_user)
) -> bool:
    """
    Verificar se usuário pode acessar dados de outro usuário
    """
    auth_service = AuthService(None)  # Não precisamos do db aqui
    return auth_service.can_access_user_data(current_user, target_user_id)

def can_modify_user(
    target_user_id: int,
    current_user: User = Depends(get_current_active_user)
) -> bool:
    """
    Verificar se usuário pode modificar outro usuário
    """
    auth_service = AuthService(None)  # Não precisamos do db aqui
    return auth_service.can_modify_user(current_user, target_user_id)
