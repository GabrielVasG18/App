"""
Modelo de dados para Categoria
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.utils.database import Base

class Category(Base):
    __tablename__ = "categorias"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    
    # Status da categoria
    is_active = Column(Boolean, default=True)
    
    # Relacionamento com usuário (criador)
    user_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    user = relationship("User", back_populates="categories")
    
    # Relacionamento com produtos
    products = relationship("Product", back_populates="category_obj")
    
    # Campos de auditoria
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}')>"
    
    @property
    def product_count(self):
        """Contar produtos ativos nesta categoria"""
        from app.models.product import Product
        from app.utils.database import SessionLocal
        db = SessionLocal()
        try:
            count = db.query(Product).filter(
                Product.category_id == self.id,
                Product.is_active == True
            ).count()
            return count
        finally:
            db.close()
    
    def to_dict(self):
        """Converter modelo para dicionário"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "is_active": self.is_active,
            "user_id": self.user_id,
            "product_count": self.product_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
