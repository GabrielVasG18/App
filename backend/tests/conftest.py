"""
Configuração de testes para o backend
"""
import pytest
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Configurar variáveis de ambiente para testes
os.environ["ENVIRONMENT"] = "testing"
os.environ["DEBUG"] = "True"

from app.main import app
from app.utils.database import get_db, Base
from app.models.user import User
from app.models.product import Product
from app.services.user_service import UserService
from app.services.auth_service import AuthService

# Configurar banco de dados em memória para testes
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    """
    Override da dependência get_db para testes
    """
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Substituir a dependência get_db
app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def setup_database():
    """
    Configurar banco de dados de teste
    """
    # Criar todas as tabelas
    Base.metadata.create_all(bind=engine)
    yield
    # Limpar após os testes
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session(setup_database):
    """
    Sessão do banco de dados para testes
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def client(db_session):
    """
    Cliente de teste FastAPI
    """
    return TestClient(app)

@pytest.fixture
def test_user_data():
    """
    Dados de usuário para testes
    """
    return {
        "email": "test@example.com",
        "username": "testuser",
        "full_name": "Test User",
        "password": "testpassword123",
        "phone": "+5511999999999",
        "bio": "Test user bio"
    }

@pytest.fixture
def test_user(db_session, test_user_data):
    """
    Criar usuário de teste
    """
    # Verificar se usuário já existe
    existing_user = db_session.query(User).filter(User.email == test_user_data["email"]).first()
    if existing_user:
        return existing_user
    
    user_service = UserService(db_session)
    user = user_service.create_user(
        UserCreate(**test_user_data)
    )
    return user

@pytest.fixture
def test_superuser_data():
    """
    Dados de superusuário para testes
    """
    return {
        "email": "admin@example.com",
        "username": "admin",
        "full_name": "Admin User",
        "password": "adminpassword123",
        "is_superuser": True
    }

@pytest.fixture
def test_superuser(db_session, test_superuser_data):
    """
    Criar superusuário de teste
    """
    # Verificar se superusuário já existe
    existing_user = db_session.query(User).filter(User.email == test_superuser_data["email"]).first()
    if existing_user:
        existing_user.is_superuser = True
        db_session.commit()
        return existing_user
    
    user_service = UserService(db_session)
    user = user_service.create_user(
        UserCreate(**test_superuser_data)
    )
    user.is_superuser = True
    db_session.commit()
    return user

@pytest.fixture
def auth_headers(client, test_user):
    """
    Headers de autenticação para testes
    """
    login_data = {
        "email": test_user.email,
        "password": "testpassword123"
    }
    
    response = client.post("/api/v1/auth/login", json=login_data)
    token = response.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def superuser_headers(client, test_superuser):
    """
    Headers de autenticação para superusuário
    """
    login_data = {
        "email": test_superuser.email,
        "password": "adminpassword123"
    }
    
    response = client.post("/api/v1/auth/login", json=login_data)
    token = response.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def test_product_data():
    """
    Dados de produto para testes
    """
    return {
        "name": "Test Product",
        "description": "This is a test product",
        "price": 99.99,
        "currency": "BRL",
        "category": "Test Category",
        "tags": "test, product, example",
        "stock_quantity": 10,
        "is_featured": False
    }

@pytest.fixture
def test_product(db_session, test_user, test_product_data):
    """
    Criar produto de teste
    """
    product = Product(
        **test_product_data,
        user_id=test_user.id
    )
    
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    return product

# Importar schemas para os fixtures
from app.schemas.user import UserCreate
