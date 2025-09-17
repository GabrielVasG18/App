"""
Serviço para Order (Pedido)
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from fastapi import HTTPException, status
from decimal import Decimal
from datetime import datetime
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus
from app.models.customer import Customer
from app.schemas.order import OrderCreate, OrderUpdate, OrderStatsResponse

class OrderService:
    def __init__(self, db: Session):
        self.db = db
    
    def generate_order_number(self, user_id: int) -> str:
        """
        Gerar número único do pedido
        """
        # Contar pedidos do usuário para gerar número sequencial
        count = self.db.query(Order).filter(Order.user_id == user_id).count()
        order_number = f"ORD-{user_id:04d}-{(count + 1):06d}"
        
        # Verificar se o número já existe (muito improvável, mas por segurança)
        while self.db.query(Order).filter(Order.order_number == order_number).first():
            count += 1
            order_number = f"ORD-{user_id:04d}-{(count + 1):06d}"
        
        return order_number
    
    def calculate_totals(self, order_items: List[dict]) -> dict:
        """
        Calcular totais do pedido
        """
        subtotal = Decimal('0.00')
        
        for item in order_items:
            quantity = Decimal(str(item['quantity']))
            unit_price = Decimal(str(item['unit_price']))
            item_total = quantity * unit_price
            subtotal += item_total
        
        # Por enquanto, tax_amount, shipping_amount e discount_amount são 0
        # Em uma implementação real, você calcularia baseado em regras de negócio
        tax_amount = Decimal('0.00')
        shipping_amount = Decimal('0.00')
        discount_amount = Decimal('0.00')
        
        total_amount = subtotal + tax_amount + shipping_amount - discount_amount
        
        return {
            'subtotal': subtotal,
            'tax_amount': tax_amount,
            'shipping_amount': shipping_amount,
            'discount_amount': discount_amount,
            'total_amount': total_amount
        }
    
    def create_order(self, order_data: OrderCreate, user_id: int) -> Order:
        """
        Criar novo pedido
        """
        # Verificar se o cliente pertence ao usuário
        customer = self.db.query(Customer).filter(
            and_(
                Customer.id == order_data.customer_id,
                Customer.user_id == user_id
            )
        ).first()
        
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cliente não encontrado"
            )
        
        # Gerar número do pedido
        order_number = self.generate_order_number(user_id)
        
        # Calcular totais
        totals = self.calculate_totals(order_data.order_items)
        
        # Criar pedido
        order = Order(
            order_number=order_number,
            customer_id=order_data.customer_id,
            user_id=user_id,
            status=order_data.status,
            payment_status=order_data.payment_status,
            subtotal=totals['subtotal'],
            tax_amount=totals['tax_amount'],
            shipping_amount=totals['shipping_amount'],
            discount_amount=totals['discount_amount'],
            total_amount=totals['total_amount'],
            shipping_address=order_data.shipping_address,
            shipping_city=order_data.shipping_city,
            shipping_state=order_data.shipping_state,
            shipping_zip_code=order_data.shipping_zip_code,
            notes=order_data.notes,
            internal_notes=order_data.internal_notes
        )
        
        self.db.add(order)
        self.db.flush()  # Para obter o ID do pedido
        
        # Criar itens do pedido
        for item_data in order_data.order_items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item_data.product_id,
                product_name=item_data.product_name,
                product_sku=item_data.product_sku,
                quantity=item_data.quantity,
                unit_price=item_data.unit_price,
                total_price=item_data.total_price
            )
            self.db.add(order_item)
        
        self.db.commit()
        self.db.refresh(order)
        
        return order
    
    def get_order_by_id(self, order_id: int, user_id: int) -> Optional[Order]:
        """
        Obter pedido por ID
        """
        return self.db.query(Order).filter(
            and_(
                Order.id == order_id,
                Order.user_id == user_id
            )
        ).first()
    
    def get_orders(
        self, 
        user_id: int, 
        skip: int = 0, 
        limit: int = 100,
        status: Optional[OrderStatus] = None,
        payment_status: Optional[PaymentStatus] = None,
        customer_id: Optional[int] = None
    ) -> List[Order]:
        """
        Listar pedidos do usuário
        """
        query = self.db.query(Order).filter(Order.user_id == user_id)
        
        if status:
            query = query.filter(Order.status == status)
        
        if payment_status:
            query = query.filter(Order.payment_status == payment_status)
        
        if customer_id:
            query = query.filter(Order.customer_id == customer_id)
        
        return query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    
    def get_orders_count(
        self, 
        user_id: int,
        status: Optional[OrderStatus] = None,
        payment_status: Optional[PaymentStatus] = None,
        customer_id: Optional[int] = None
    ) -> int:
        """
        Contar pedidos do usuário
        """
        query = self.db.query(Order).filter(Order.user_id == user_id)
        
        if status:
            query = query.filter(Order.status == status)
        
        if payment_status:
            query = query.filter(Order.payment_status == payment_status)
        
        if customer_id:
            query = query.filter(Order.customer_id == customer_id)
        
        return query.count()
    
    def update_order(
        self, 
        order_id: int, 
        order_data: OrderUpdate, 
        user_id: int
    ) -> Order:
        """
        Atualizar pedido
        """
        order = self.get_order_by_id(order_id, user_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pedido não encontrado"
            )
        
        # Verificar se o cliente pertence ao usuário (se estiver sendo alterado)
        if order_data.customer_id and order_data.customer_id != order.customer_id:
            customer = self.db.query(Customer).filter(
                and_(
                    Customer.id == order_data.customer_id,
                    Customer.user_id == user_id
                )
            ).first()
            
            if not customer:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Cliente não encontrado"
                )
        
        # Atualizar campos
        update_data = order_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(order, field, value)
        
        # Atualizar timestamps baseado no status
        if order_data.status == OrderStatus.SHIPPED and not order.shipped_at:
            order.shipped_at = datetime.utcnow()
        elif order_data.status == OrderStatus.DELIVERED and not order.delivered_at:
            order.delivered_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(order)
        
        return order
    
    def delete_order(self, order_id: int, user_id: int) -> bool:
        """
        Deletar pedido
        """
        order = self.get_order_by_id(order_id, user_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pedido não encontrado"
            )
        
        self.db.delete(order)
        self.db.commit()
        
        return True
    
    def get_order_stats(self, user_id: int) -> OrderStatsResponse:
        """
        Obter estatísticas de pedidos
        """
        # Contar pedidos por status
        total_orders = self.db.query(Order).filter(Order.user_id == user_id).count()
        pending_orders = self.db.query(Order).filter(
            and_(Order.user_id == user_id, Order.status == OrderStatus.PENDING)
        ).count()
        confirmed_orders = self.db.query(Order).filter(
            and_(Order.user_id == user_id, Order.status == OrderStatus.CONFIRMED)
        ).count()
        processing_orders = self.db.query(Order).filter(
            and_(Order.user_id == user_id, Order.status == OrderStatus.PROCESSING)
        ).count()
        shipped_orders = self.db.query(Order).filter(
            and_(Order.user_id == user_id, Order.status == OrderStatus.SHIPPED)
        ).count()
        delivered_orders = self.db.query(Order).filter(
            and_(Order.user_id == user_id, Order.status == OrderStatus.DELIVERED)
        ).count()
        cancelled_orders = self.db.query(Order).filter(
            and_(Order.user_id == user_id, Order.status == OrderStatus.CANCELLED)
        ).count()
        refunded_orders = self.db.query(Order).filter(
            and_(Order.user_id == user_id, Order.status == OrderStatus.REFUNDED)
        ).count()
        
        # Calcular receitas
        total_revenue = self.db.query(func.sum(Order.total_amount)).filter(
            Order.user_id == user_id
        ).scalar() or Decimal('0.00')
        
        pending_revenue = self.db.query(func.sum(Order.total_amount)).filter(
            and_(Order.user_id == user_id, Order.payment_status == PaymentStatus.PENDING)
        ).scalar() or Decimal('0.00')
        
        paid_revenue = self.db.query(func.sum(Order.total_amount)).filter(
            and_(Order.user_id == user_id, Order.payment_status == PaymentStatus.PAID)
        ).scalar() or Decimal('0.00')
        
        return OrderStatsResponse(
            total_orders=total_orders,
            pending_orders=pending_orders,
            confirmed_orders=confirmed_orders,
            processing_orders=processing_orders,
            shipped_orders=shipped_orders,
            delivered_orders=delivered_orders,
            cancelled_orders=cancelled_orders,
            refunded_orders=refunded_orders,
            total_revenue=total_revenue,
            pending_revenue=pending_revenue,
            paid_revenue=paid_revenue
        )
