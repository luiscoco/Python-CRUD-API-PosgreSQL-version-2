import logging
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from . import crud, models, schemas
from .database import SessionLocal, engine

# Setup Logging for Enterprise environment observability
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def read_root():
    logger.info("Root endpoint accessed")
    return {"message": "Welcome to the Customer Search API"}


@app.get("/customers/search", response_model=List[schemas.Customer])
def search_customers(
    name: Optional[str] = None, 
    email: Optional[str] = None, 
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    logger.info(f"Searching customers - name: {name}, email: {email}, skip: {skip}, limit: {limit}")
    customers = crud.get_customers_advanced(db, name=name, email=email, skip=skip, limit=limit)
    logger.info(f"Found {len(customers)} customers.")
    return customers

@app.post("/customers/", response_model=schemas.Customer)
def create_customer(customer: schemas.CustomerCreate, db: Session = Depends(get_db)):
    logger.info(f"Attempting to create generic customer with email: {customer.email}")
    db_customer = crud.get_customer_by_email(db, email=customer.email)
    if db_customer:
        logger.warning(f"Customer creation failed: Email {customer.email} already registered")
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_customer = crud.create_customer(db=db, customer=customer)
    logger.info(f"Customer {new_customer.id} created successfully")
    return new_customer

@app.get("/customers/{customer_id}", response_model=schemas.Customer)
def read_customer(customer_id: int, db: Session = Depends(get_db)):
    logger.info(f"Fetching customer by ID: {customer_id}")
    db_customer = crud.get_customer(db, customer_id=customer_id)
    if db_customer is None:
        logger.warning(f"Customer ID {customer_id} not found")
        raise HTTPException(status_code=404, detail="Customer not found")
    return db_customer

@app.put("/customers/{customer_id}", response_model=schemas.Customer)
def update_customer(customer_id: int, customer: schemas.CustomerCreate, db: Session = Depends(get_db)):
    logger.info(f"Updating customer ID: {customer_id}")
    db_customer = crud.update_customer(db, customer_id=customer_id, customer=customer)
    if db_customer is None:
        logger.warning(f"Failed to update - Customer ID {customer_id} not found")
        raise HTTPException(status_code=404, detail="Customer not found")
    logger.info(f"Customer ID {customer_id} updated successfully")
    return db_customer

@app.delete("/customers/{customer_id}", response_model=schemas.Customer)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    logger.info(f"Deleting customer ID: {customer_id}")
    db_customer = crud.delete_customer(db, customer_id=customer_id)
    if db_customer is None:
        logger.warning(f"Failed to delete - Customer ID {customer_id} not found")
        raise HTTPException(status_code=404, detail="Customer not found")
    logger.info(f"Customer ID {customer_id} deleted successfully")
    return db_customer
