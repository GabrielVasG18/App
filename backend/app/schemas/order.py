"""
Schemas Pydantic para Order (Pedido)
"""
from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from app.models.order import OrderStatus, PaymentStatus

class OrderItemBase(BaseModel):
    """Schema base para item do pedido"""
    product_id: Optional[int] = None
    product_name: str
    product_sku: Optional[str] = None
    quantity: int = 1
    unit_price: Decimal
    total_price: Decimal
    
    @validator('quantity')
    def validate_quantity(cls, v):
        if v < 1:
            raise ValueError('Quantidade deve ser pelo menos 1')
        return v
    
    @validator('unit_price')
    def validate_unit_price(cls, v):
        if v < 0:
            raise ValueError('Preço unitário não pode ser negativo')
        return v
    
    @validator('total_price')
    def validate_total_price(cls, v):
        if v < 0:
            raise ValueError('Preço total não pode ser negativo')
        return v

class OrderItemCreate(OrderItemBase):
    """Schema para criação de item do pedido"""
    pass

class OrderItemResponse(OrderItemBase):
    """Schema para resposta de item do pedido"""
    id: int
    order_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class OrderBase(BaseModel):
    """Schema base para pedido"""
    customer_id: int
    status: OrderStatus = OrderStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.PENDING
    subtotal: Decimal = Decimal('0.00')
    tax_amount: Decimal = Decimal('0.00')
    shipping_amount: Decimal = Decimal('0.00')
    discount_amount: Decimal = Decimal('0.00')
    total_amount: Decimal = Decimal('0.00')
    shipping_address: Optional[str] = None
    shipping_city: Optional[str] = None
    shipping_state: Optional[str] = None
    shipping_zip_code: Optional[str] = None
    notes: Optional[str] = None
    internal_notes: Optional[str] = None
    
    @validator('subtotal', 'tax_amount', 'shipping_amount', 'discount_amount', 'total_amount')
    def validate_amounts(cls, v):
        if v < 0:
            raise ValueError('Valores não podem ser negativos')
        return v
    
    @validator('shipping_state')
    def validate_shipping_state(cls, v):
        if v is not None and len(v.strip()) > 0:
            if len(v.strip()) != 2:
                raise ValueError('Estado deve ter exatamente 2 caracteres (UF)')
            return v.strip().upper()
        return v

class OrderCreate(OrderBase):
    """Schema para criação de pedido"""
    order_items: List[OrderItemCreate] = []
    
    @validator('order_items')
    def validate_order_items(cls, v):
        if not v:
            raise ValueError('Pedido deve ter pelo menos um item')
        return v

class OrderUpdate(BaseModel):
    """Schema para atualização de pedido"""
    customer_id: Optional[int] = None
    status: Optional[OrderStatus] = None
    payment_status: Optional[PaymentStatus] = None
    subtotal: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    shipping_amount: Optional[Decimal] = None
    discount_amount: Optional[Decimal] = None
    total_amount: Optional[Decimal] = None
    shipping_address: Optional[str] = None
    shipping_city: Optional[str] = None
    shipping_state: Optional[str] = None
    shipping_zip_code: Optional[str] = None
    notes: Optional[str] = None
    internal_notes: Optional[str] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    
    @validator('subtotal', 'tax_amount', 'shipping_amount', 'discount_amount', 'total_amount')
    def validate_amounts(cls, v):
        if v is not None and v < 0:
            raise ValueError('Valores não podem ser negativos')
        return v
    
    @validator('shipping_state')
    def validate_shipping_state(cls, v):
        if v is not None and len(v.strip()) > 0:
            if len(v.strip()) != 2:
                raise ValueError('Estado deve ter exatamente 2 caracteres (UF)')
            return v.strip().upper()
        return v

class OrderResponse(OrderBase):
    """Schema para resposta de pedido"""
    id: int
    order_number: str
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    order_items: List[OrderItemResponse] = []
    
    class Config:
        from_attributes = True

class OrderListResponse(BaseModel):
    """Schema para lista de pedidos"""
    orders: List[OrderResponse]
    total: int
    page: int
    per_page: int
    total_pages: int

class OrderStatsResponse(BaseModel):
    """Schema para estatísticas de pedidos"""
    total_orders: int
    pending_orders: int
    confirmed_orders: int
    processing_orders: int
    shipped_orders: int
    delivered_orders: int
    cancelled_orders: int
    refunded_orders: int
    total_revenue: Decimal
    pending_revenue: Decimal
    paid_revenue: Decimal
