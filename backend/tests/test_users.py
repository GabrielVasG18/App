"""
Testes para endpoints de usuários
"""
import pytest
from fastapi.testclient import TestClient
from app.schemas.user import UserUpdate, UserPasswordChange

class TestUsers:
    """Testes para usuários"""
    
    def test_get_users_success(self, client, superuser_headers, test_user):
        """Testar listagem de usuários por superusuário"""
        response = client.get("/api/v1/users/", headers=superuser_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        
        # Verificar se o usuário de teste está na lista
        user_ids = [user["id"] for user in data]
        assert test_user.id in user_ids
    
    def test_get_users_unauthorized(self, client, auth_headers):
        """Testar listagem de usuários sem permissão"""
        response = client.get("/api/v1/users/", headers=auth_headers)
        
        assert response.status_code == 403
        assert "Apenas superusuários" in response.json()["detail"]
    
    def test_get_my_profile_success(self, client, auth_headers, test_user):
        """Testar obter perfil do usuário atual"""
        response = client.get("/api/v1/users/me", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user.id
        assert data["email"] == test_user.email
        assert data["username"] == test_user.username
        assert data["full_name"] == test_user.full_name
    
    def test_get_my_profile_no_auth(self, client):
        """Testar obter perfil sem autenticação"""
        response = client.get("/api/v1/users/me")
        
        assert response.status_code == 403
    
    def test_update_my_profile_success(self, client, auth_headers, test_user):
        """Testar atualização do perfil do usuário atual"""
        update_data = {
            "full_name": "Updated Test User",
            "phone": "+5511888888888",
            "bio": "Updated bio"
        }
        
        response = client.put("/api/v1/users/me", json=update_data, headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == update_data["full_name"]
        assert data["phone"] == update_data["phone"]
        assert data["bio"] == update_data["bio"]
        assert data["id"] == test_user.id
    
    def test_update_my_profile_invalid_data(self, client, auth_headers):
        """Testar atualização com dados inválidos"""
        update_data = {
            "username": "ab",  # Muito curto
            "email": "invalid-email"
        }
        
        response = client.put("/api/v1/users/me", json=update_data, headers=auth_headers)
        
        assert response.status_code == 422
    
    def test_change_password_success(self, client, auth_headers, test_user):
        """Testar alteração de senha com sucesso"""
        password_data = {
            "current_password": "testpassword123",
            "new_password": "newpassword123"
        }
        
        response = client.post("/api/v1/users/me/change-password", json=password_data, headers=auth_headers)
        
        assert response.status_code == 200
        assert "Senha alterada com sucesso" in response.json()["message"]
    
    def test_change_password_wrong_current(self, client, auth_headers):
        """Testar alteração de senha com senha atual incorreta"""
        password_data = {
            "current_password": "wrongpassword",
            "new_password": "newpassword123"
        }
        
        response = client.post("/api/v1/users/me/change-password", json=password_data, headers=auth_headers)
        
        assert response.status_code == 400
        assert "Senha atual incorreta" in response.json()["detail"]
    
    def test_change_password_weak_new(self, client, auth_headers):
        """Testar alteração de senha com nova senha fraca"""
        password_data = {
            "current_password": "testpassword123",
            "new_password": "123"  # Muito curta
        }
        
        response = client.post("/api/v1/users/me/change-password", json=password_data, headers=auth_headers)
        
        assert response.status_code == 422
    
    def test_get_my_stats_success(self, client, auth_headers, test_user):
        """Testar obter estatísticas do usuário atual"""
        response = client.get("/api/v1/users/me/stats", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == test_user.id
        assert "total_products" in data
        assert "active_products" in data
        assert "featured_products" in data
        assert "account_created" in data
        assert "is_verified" in data
    
    def test_get_user_by_id_success(self, client, auth_headers, test_user):
        """Testar obter usuário por ID (próprio usuário)"""
        response = client.get(f"/api/v1/users/{test_user.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user.id
        assert data["email"] == test_user.email
    
    def test_get_user_by_id_other_user(self, client, auth_headers, test_superuser):
        """Testar obter usuário por ID (outro usuário)"""
        response = client.get(f"/api/v1/users/{test_superuser.id}", headers=auth_headers)
        
        assert response.status_code == 403
        assert "Acesso negado" in response.json()["detail"]
    
    def test_get_user_by_id_superuser(self, client, superuser_headers, test_user):
        """Testar obter usuário por ID (superusuário)"""
        response = client.get(f"/api/v1/users/{test_user.id}", headers=superuser_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user.id
    
    def test_get_user_by_id_nonexistent(self, client, auth_headers):
        """Testar obter usuário inexistente"""
        response = client.get("/api/v1/users/99999", headers=auth_headers)
        
        assert response.status_code == 404
        assert "Usuário não encontrado" in response.json()["detail"]
    
    def test_update_user_success(self, client, auth_headers, test_user):
        """Testar atualização de usuário (próprio usuário)"""
        update_data = {
            "full_name": "Updated Name",
            "bio": "Updated bio"
        }
        
        response = client.put(f"/api/v1/users/{test_user.id}", json=update_data, headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == update_data["full_name"]
        assert data["bio"] == update_data["bio"]
    
    def test_update_user_other_user(self, client, auth_headers, test_superuser):
        """Testar atualização de outro usuário"""
        update_data = {"full_name": "Hacked Name"}
        
        response = client.put(f"/api/v1/users/{test_superuser.id}", json=update_data, headers=auth_headers)
        
        assert response.status_code == 403
        assert "Acesso negado" in response.json()["detail"]
    
    def test_update_user_superuser(self, client, superuser_headers, test_user):
        """Testar atualização de usuário por superusuário"""
        update_data = {
            "full_name": "Updated by Admin",
            "is_active": False
        }
        
        response = client.put(f"/api/v1/users/{test_user.id}", json=update_data, headers=superuser_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == update_data["full_name"]
        assert data["is_active"] == update_data["is_active"]
    
    def test_delete_user_success(self, client, superuser_headers, db_session):
        """Testar deleção de usuário por superusuário"""
        # Criar usuário temporário para deletar
        from app.services.user_service import UserService
        from app.schemas.user import UserCreate
        user_service = UserService(db_session)
        temp_user = user_service.create_user(
            UserCreate(
                email="temp@example.com",
                username="tempuser",
                full_name="Temp User",
                password="temppassword123"
            )
        )
        
        response = client.delete(f"/api/v1/users/{temp_user.id}", headers=superuser_headers)
        
        assert response.status_code == 200
        assert "Usuário deletado com sucesso" in response.json()["message"]
    
    def test_delete_user_unauthorized(self, client, auth_headers, test_user):
        """Testar deleção de usuário sem permissão"""
        response = client.delete(f"/api/v1/users/{test_user.id}", headers=auth_headers)
        
        assert response.status_code == 403
        assert "Apenas superusuários" in response.json()["detail"]
    
    def test_get_user_stats_success(self, client, auth_headers, test_user):
        """Testar obter estatísticas de usuário"""
        response = client.get(f"/api/v1/users/{test_user.id}/stats", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == test_user.id
        assert "total_products" in data
    
    def test_get_user_stats_other_user(self, client, auth_headers, test_superuser):
        """Testar obter estatísticas de outro usuário"""
        response = client.get(f"/api/v1/users/{test_superuser.id}/stats", headers=auth_headers)
        
        assert response.status_code == 403
        assert "Acesso negado" in response.json()["detail"]
    
    def test_search_users_success(self, client, superuser_headers, test_user):
        """Testar busca de usuários por superusuário"""
        response = client.get("/api/v1/users/search/?q=test", headers=superuser_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # Verificar se o usuário de teste está nos resultados
        user_ids = [user["id"] for user in data]
        assert test_user.id in user_ids
    
    def test_search_users_unauthorized(self, client, auth_headers):
        """Testar busca de usuários sem permissão"""
        response = client.get("/api/v1/users/search/?q=test", headers=auth_headers)
        
        assert response.status_code == 403
        assert "Apenas superusuários" in response.json()["detail"]
    
    def test_search_users_empty_query(self, client, superuser_headers):
        """Testar busca de usuários com query vazia"""
        response = client.get("/api/v1/users/search/?q=", headers=superuser_headers)
        
        assert response.status_code == 200  # Query vazia retorna lista vazia
