"""
Testes para endpoints de autenticação
"""
import pytest
from fastapi.testclient import TestClient
from app.schemas.user import UserCreate, UserLogin

class TestAuth:
    """Testes para autenticação"""
    
    def test_register_user_success(self, client, test_user_data):
        """Testar registro de usuário com sucesso"""
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["username"] == test_user_data["username"]
        assert data["full_name"] == test_user_data["full_name"]
        assert "id" in data
        assert "hashed_password" not in data  # Senha não deve ser retornada
    
    def test_register_user_duplicate_email(self, client, test_user_data, test_user):
        """Testar registro com email duplicado"""
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == 400
        assert "Email já está em uso" in response.json()["detail"]
    
    def test_register_user_duplicate_username(self, client, test_user_data, test_user):
        """Testar registro com username duplicado"""
        test_user_data["email"] = "different@example.com"
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == 400
        assert "Username já está em uso" in response.json()["detail"]
    
    def test_register_user_invalid_data(self, client):
        """Testar registro com dados inválidos"""
        invalid_data = {
            "email": "invalid-email",
            "username": "ab",  # Muito curto
            "full_name": "",   # Vazio
            "password": "123"  # Muito curto
        }
        
        response = client.post("/api/v1/auth/register", json=invalid_data)
        assert response.status_code == 422
    
    def test_login_success(self, client, test_user):
        """Testar login com sucesso"""
        login_data = {
            "email": test_user.email,
            "password": "testpassword123"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
    
    def test_login_invalid_credentials(self, client, test_user):
        """Testar login com credenciais inválidas"""
        login_data = {
            "email": test_user.email,
            "password": "wrongpassword"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
        assert "Email ou senha incorretos" in response.json()["detail"]
    
    def test_login_nonexistent_user(self, client):
        """Testar login com usuário inexistente"""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "password123"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
        assert "Email ou senha incorretos" in response.json()["detail"]
    
    def test_get_current_user_success(self, client, auth_headers, test_user):
        """Testar obter usuário atual com token válido"""
        response = client.get("/api/v1/auth/me", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user.id
        assert data["email"] == test_user.email
        assert data["username"] == test_user.username
    
    def test_get_current_user_no_token(self, client):
        """Testar obter usuário atual sem token"""
        response = client.get("/api/v1/auth/me")
        
        assert response.status_code == 403
    
    def test_get_current_user_invalid_token(self, client):
        """Testar obter usuário atual com token inválido"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 401
    
    def test_logout_success(self, client, auth_headers):
        """Testar logout com sucesso"""
        response = client.post("/api/v1/auth/logout", headers=auth_headers)
        
        assert response.status_code == 200
        assert "Logout realizado com sucesso" in response.json()["message"]
    
    def test_check_email_available(self, client):
        """Testar verificação de email disponível"""
        response = client.get("/api/v1/auth/check-email/available@example.com")
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "available@example.com"
        assert data["available"] == True
    
    def test_check_email_unavailable(self, client, test_user):
        """Testar verificação de email indisponível"""
        response = client.get(f"/api/v1/auth/check-email/{test_user.email}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email
        assert data["available"] == False
    
    def test_check_username_available(self, client):
        """Testar verificação de username disponível"""
        response = client.get("/api/v1/auth/check-username/availableuser")
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "availableuser"
        assert data["available"] == True
    
    def test_check_username_unavailable(self, client, test_user):
        """Testar verificação de username indisponível"""
        response = client.get(f"/api/v1/auth/check-username/{test_user.username}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == test_user.username
        assert data["available"] == False
    
    def test_verify_email_success(self, client, superuser_headers, test_user):
        """Testar verificação de email por superusuário"""
        response = client.post(
            f"/api/v1/auth/verify-email/{test_user.id}",
            headers=superuser_headers
        )
        
        assert response.status_code == 200
        assert "Email verificado com sucesso" in response.json()["message"]
    
    def test_verify_email_unauthorized(self, client, auth_headers, test_user):
        """Testar verificação de email sem permissão"""
        response = client.post(
            f"/api/v1/auth/verify-email/{test_user.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 403
        assert "Apenas superusuários podem verificar emails" in response.json()["detail"]
    
    def test_verify_email_nonexistent_user(self, client, superuser_headers):
        """Testar verificação de email de usuário inexistente"""
        response = client.post(
            "/api/v1/auth/verify-email/99999",
            headers=superuser_headers
        )
        
        assert response.status_code == 404
        assert "Usuário não encontrado" in response.json()["detail"]
