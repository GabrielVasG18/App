"""
Endpoints de autenticação
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.services.auth_service import AuthService
from app.schemas.user import UserCreate, UserLogin, Token, UserResponse
from app.middleware.auth_middleware import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["autenticação"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Registrar novo usuário
    """
    auth_service = AuthService(db)
    user = auth_service.register(user_data)
    return user

@router.post("/login")
async def login(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    """
    Fazer login do usuário
    """
    auth_service = AuthService(db)
    return auth_service.login(login_data)

@router.post("/refresh", response_model=Token)
async def refresh_token(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Renovar token de acesso
    """
    auth_service = AuthService(db)
    # Em uma implementação real, você receberia o token atual
    # Por simplicidade, vamos usar o usuário atual
    return auth_service.refresh_token("")

@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Fazer logout do usuário
    """
    auth_service = AuthService(db)
    success = auth_service.logout(current_user.id)
    
    if success:
        return {"message": "Logout realizado com sucesso"}
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Erro ao fazer logout"
        )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """
    Obter informações do usuário atual
    """
    return current_user

@router.post("/verify-email/{user_id}")
async def verify_email(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Verificar email do usuário (apenas superusuários)
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas superusuários podem verificar emails"
        )
    
    auth_service = AuthService(db)
    success = auth_service.verify_user_email(user_id)
    
    if success:
        return {"message": "Email verificado com sucesso"}
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado"
        )

@router.get("/check-email/{email}")
async def check_email_availability(
    email: str,
    db: Session = Depends(get_db)
):
    """
    Verificar se email está disponível
    """
    auth_service = AuthService(db)
    user = auth_service.user_service.get_user_by_email(email)
    
    return {
        "email": email,
        "available": user is None
    }

@router.get("/check-username/{username}")
async def check_username_availability(
    username: str,
    db: Session = Depends(get_db)
):
    """
    Verificar se username está disponível
    """
    auth_service = AuthService(db)
    user = auth_service.user_service.get_user_by_username(username)
    
    return {
        "username": username,
        "available": user is None
    }
