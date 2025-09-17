"""
Modelo Order (Pedido)
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Numeric, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.utils.database import Base

class OrderStatus(str, enum.Enum):
    """Status do pedido"""
    PENDING = "pending"  # Pendente
    CONFIRMED = "confirmed"  # Confirmado
    PROCESSING = "processing"  # Processando
    SHIPPED = "shipped"  # Enviado
    DELIVERED = "delivered"  # Entregue
    CANCELLED = "cancelled"  # Cancelado
    REFUNDED = "refunded"  # Reembolsado

class PaymentStatus(str, enum.Enum):
    """Status do pagamento"""
    PENDING = "pending"  # Pendente
    PAID = "paid"  # Pago
    FAILED = "failed"  # Falhou
    REFUNDED = "refunded"  # Reembolsado

class Order(Base):
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(50), unique=True, index=True, nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING, nullable=False)
    payment_status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    
    # Dados do cliente
    customer_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    customer = relationship("Customer", back_populates="orders")
    
    # Dados do pedido
    subtotal = Column(Numeric(10, 2), nullable=False, default=0.00)
    tax_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    shipping_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    discount_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    total_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    
    # Endereço de entrega
    shipping_address = Column(Text, nullable=True)
    shipping_city = Column(String(100), nullable=True)
    shipping_state = Column(String(2), nullable=True)
    shipping_zip_code = Column(String(10), nullable=True)
    
    # Observações
    notes = Column(Text, nullable=True)
    internal_notes = Column(Text, nullable=True)
    
    # Relacionamento com usuário (dono do pedido)
    user_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    user = relationship("User", back_populates="orders")
    
    # Relacionamento com itens do pedido
    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    shipped_at = Column(DateTime(timezone=True), nullable=True)
    delivered_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<Order(id={self.id}, order_number='{self.order_number}', status='{self.status}')>"

class OrderItem(Base):
    __tablename__ = "itens_pedido"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)
    order = relationship("Order", back_populates="order_items")
    
    # Dados do produto
    product_id = Column(Integer, ForeignKey("produtos.id"), nullable=True)
    product = relationship("Product", back_populates="order_items")
    
    # Dados do item
    product_name = Column(String(255), nullable=False)  # Nome do produto no momento do pedido
    product_sku = Column(String(100), nullable=True)  # SKU do produto no momento do pedido
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Numeric(10, 2), nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<OrderItem(id={self.id}, product_name='{self.product_name}', quantity={self.quantity})>"
