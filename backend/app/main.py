"""
Aplicação principal FastAPI
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
import os
from dotenv import load_dotenv

from app.utils.database import get_db, test_connection, create_tables
from app.api.v1 import auth_router, users_router, products_router, categories_router, customers_router, orders_router

# Carregar variáveis de ambiente
load_dotenv()

# Criar aplicação FastAPI
app = FastAPI(
    title="BizManager API",
    description="API para sistema de gestão empresarial com FastAPI e MySQL",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # ReDoc
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar domínios específicos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers da API
app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")
app.include_router(categories_router, prefix="/api/v1")
app.include_router(customers_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")

@app.on_event("startup")
async def startup_event():
    """
    Evento executado na inicialização da aplicação
    """
    print("🚀 Iniciando aplicação...")
    
    # Testar conexão com o banco de dados
    if test_connection():
        print("✅ Banco de dados conectado com sucesso!")
        # Criar tabelas se não existirem
        create_tables()
        print("✅ Tabelas criadas/verificadas com sucesso!")
    else:
        print("❌ Erro ao conectar com o banco de dados!")

@app.get("/")
async def root():
    """
    Endpoint raiz da API
    """
    return {
        "message": "Bem-vindo à API do BizManager!",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """
    Endpoint para verificar saúde da aplicação
    """
    try:
        # Testar conexão com o banco
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "connected",
            "message": "Aplicação funcionando corretamente!"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }

@app.get("/info")
async def app_info():
    """
    Informações sobre a aplicação
    """
    return {
        "app_name": "BizManager API",
        "version": "1.0.0",
        "environment": os.getenv("ENVIRONMENT", "development"),
        "debug": os.getenv("DEBUG", "False"),
        "database_host": os.getenv("DB_HOST"),
        "database_name": os.getenv("DB_NAME")
    }

if __name__ == "__main__":
    import uvicorn
    
    # Configurações do servidor
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    print(f"🌐 Servidor rodando em: http://{host}:{port}")
    print(f"📚 Documentação: http://{host}:{port}/docs")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )
