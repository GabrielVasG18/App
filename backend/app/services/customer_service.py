"""
Serviço para Customer (Cliente)
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from fastapi import HTTPException, status
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate

class CustomerService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_customer(self, customer_data: CustomerCreate, user_id: int) -> Customer:
        """
        Criar novo cliente
        """
        # Verificar se já existe cliente com mesmo email para o usuário
        if customer_data.email:
            existing_customer = self.db.query(Customer).filter(
                and_(
                    Customer.email == customer_data.email,
                    Customer.user_id == user_id
                )
            ).first()
            if existing_customer:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Já existe um cliente com este email"
                )
        
        # Verificar se já existe cliente com mesmo documento para o usuário
        if customer_data.document:
            existing_customer = self.db.query(Customer).filter(
                and_(
                    Customer.document == customer_data.document,
                    Customer.user_id == user_id
                )
            ).first()
            if existing_customer:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Já existe um cliente com este documento"
                )
        
        customer = Customer(
            **customer_data.dict(),
            user_id=user_id
        )
        
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        
        return customer
    
    def get_customer_by_id(self, customer_id: int, user_id: int) -> Optional[Customer]:
        """
        Obter cliente por ID
        """
        return self.db.query(Customer).filter(
            and_(
                Customer.id == customer_id,
                Customer.user_id == user_id
            )
        ).first()
    
    def get_customers(
        self, 
        user_id: int, 
        skip: int = 0, 
        limit: int = 100,
        search: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[Customer]:
        """
        Listar clientes do usuário
        """
        query = self.db.query(Customer).filter(Customer.user_id == user_id)
        
        # Filtro por status ativo
        if is_active is not None:
            query = query.filter(Customer.is_active == is_active)
        
        # Filtro por busca
        if search:
            search_filter = or_(
                Customer.name.ilike(f"%{search}%"),
                Customer.email.ilike(f"%{search}%"),
                Customer.phone.ilike(f"%{search}%"),
                Customer.document.ilike(f"%{search}%")
            )
            query = query.filter(search_filter)
        
        return query.offset(skip).limit(limit).all()
    
    def get_customers_count(
        self, 
        user_id: int,
        search: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> int:
        """
        Contar clientes do usuário
        """
        query = self.db.query(Customer).filter(Customer.user_id == user_id)
        
        if is_active is not None:
            query = query.filter(Customer.is_active == is_active)
        
        if search:
            search_filter = or_(
                Customer.name.ilike(f"%{search}%"),
                Customer.email.ilike(f"%{search}%"),
                Customer.phone.ilike(f"%{search}%"),
                Customer.document.ilike(f"%{search}%")
            )
            query = query.filter(search_filter)
        
        return query.count()
    
    def update_customer(
        self, 
        customer_id: int, 
        customer_data: CustomerUpdate, 
        user_id: int
    ) -> Customer:
        """
        Atualizar cliente
        """
        customer = self.get_customer_by_id(customer_id, user_id)
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cliente não encontrado"
            )
        
        # Verificar email duplicado se estiver sendo alterado
        if customer_data.email and customer_data.email != customer.email:
            existing_customer = self.db.query(Customer).filter(
                and_(
                    Customer.email == customer_data.email,
                    Customer.user_id == user_id,
                    Customer.id != customer_id
                )
            ).first()
            if existing_customer:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Já existe um cliente com este email"
                )
        
        # Verificar documento duplicado se estiver sendo alterado
        if customer_data.document and customer_data.document != customer.document:
            existing_customer = self.db.query(Customer).filter(
                and_(
                    Customer.document == customer_data.document,
                    Customer.user_id == user_id,
                    Customer.id != customer_id
                )
            ).first()
            if existing_customer:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Já existe um cliente com este documento"
                )
        
        # Atualizar campos
        update_data = customer_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(customer, field, value)
        
        self.db.commit()
        self.db.refresh(customer)
        
        return customer
    
    def delete_customer(self, customer_id: int, user_id: int) -> bool:
        """
        Deletar cliente
        """
        customer = self.get_customer_by_id(customer_id, user_id)
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cliente não encontrado"
            )
        
        self.db.delete(customer)
        self.db.commit()
        
        return True
