from sqlalchemy.orm import Session
from . import models, schemas

def get_customers_advanced(db: Session, name: str = None, email: str = None, skip: int = 0, limit: int = 100):
    query = db.query(models.Customer)
    
    # Dynamic filtering
    if name:
        query = query.filter(models.Customer.name.ilike(f"%{name}%"))
    if email:
        query = query.filter(models.Customer.email.ilike(f"%{email}%"))
        
    # Explicit sorting by ID to guarantee consistent pagination
    query = query.order_by(models.Customer.id.asc())
    
    return query.offset(skip).limit(limit).all()

def get_customers_by_name(db: Session, name: str, skip: int = 0, limit: int = 100):
    return db.query(models.Customer).filter(models.Customer.name.ilike(f"%{name}%")).order_by(models.Customer.id.asc()).offset(skip).limit(limit).all()

def get_customers(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Customer).order_by(models.Customer.id.asc()).offset(skip).limit(limit).all()

def get_customer_by_email(db: Session, email: str):
    return db.query(models.Customer).filter(models.Customer.email == email).first()

def create_customer(db: Session, customer: schemas.CustomerCreate):
    db_customer = models.Customer(name=customer.name, email=customer.email, phone=customer.phone)
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer

def get_customer(db: Session, customer_id: int):
    return db.query(models.Customer).filter(models.Customer.id == customer_id).first()

def update_customer(db: Session, customer_id: int, customer: schemas.CustomerCreate):
    db_customer = db.query(models.Customer).filter(models.Customer.id == customer_id).first()
    if db_customer:
        db_customer.name = customer.name
        db_customer.email = customer.email
        db_customer.phone = customer.phone
        db.commit()
        db.refresh(db_customer)
    return db_customer

def delete_customer(db: Session, customer_id: int):
    db_customer = db.query(models.Customer).filter(models.Customer.id == customer_id).first()
    if db_customer:
        db.delete(db_customer)
        db.commit()
    return db_customer
