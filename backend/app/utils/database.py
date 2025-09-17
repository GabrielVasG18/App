"""
Configuração de conexão com o banco de dados MySQL
"""
import os
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Configurações do banco de dados
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DATABASE_URL = os.getenv("DATABASE_URL")

# Criar URL de conexão se não estiver definida
if not DATABASE_URL:
    DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:3306/{DB_NAME}"

# Criar engine do SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Para debug - mostra as queries SQL
    pool_pre_ping=True,  # Verifica conexões antes de usar
    pool_recycle=300,  # Recicla conexões a cada 5 minutos
)

# Criar sessão do banco de dados
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para os modelos
Base = declarative_base()

def get_db():
    """
    Dependency para obter sessão do banco de dados
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """
    Criar todas as tabelas no banco de dados
    """
    # Importar todos os modelos para que sejam registrados
    from app.models.user import User
    from app.models.product import Product
    from app.models.category import Category
    from app.models.customer import Customer
    from app.models.order import Order, OrderItem
    
    Base.metadata.create_all(bind=engine)

def test_connection():
    """
    Testar conexão com o banco de dados
    """
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        print("✅ Conexão com o banco de dados estabelecida com sucesso!")
        return True
    except Exception as e:
        print(f"❌ Erro ao conectar com o banco de dados: {e}")
        return False
