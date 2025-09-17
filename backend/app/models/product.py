"""
Modelo de dados para Produto
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.utils.database import Base

class Product(Base):
    __tablename__ = "produtos"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    currency = Column(String(3), default="BRL")
    
    # Status do produto
    is_active = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)
    stock_quantity = Column(Integer, default=0)
    
    # Categorização
    category = Column(String(100), nullable=True, index=True)
    category_id = Column(Integer, ForeignKey("categorias.id"), nullable=True)
    category_obj = relationship("Category", back_populates="products")
    tags = Column(Text, nullable=True)  # JSON string com tags
    
    # URLs e mídia
    image_url = Column(Text, nullable=True)
    thumbnail_url = Column(Text, nullable=True)
    
    # Relacionamento com usuário (criador/vendedor)
    user_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    user = relationship("User", back_populates="products")
    
    # Relacionamento com itens de pedido
    order_items = relationship("OrderItem", back_populates="product")
    
    # Campos de auditoria
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name}', price={self.price})>"
    
    def to_dict(self):
        """Converter modelo para dicionário"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "currency": self.currency,
            "is_active": self.is_active,
            "is_featured": self.is_featured,
            "stock_quantity": self.stock_quantity,
            "category": self.category,
            "tags": self.tags,
            "image_url": self.image_url,
            "thumbnail_url": self.thumbnail_url,
            "user_id": self.user_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
