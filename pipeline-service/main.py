from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text 
from database import engine, Base, get_db
from models.customer import Customer
from services.ingestion import run_ingestion

Base.metadata.create_all(bind=engine)   

app = FastAPI(title="Customer Pipeline API", version="1.0.0")

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pipeline-service"}  

@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    try:
        result = run_ingestion(db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")
    
@app.get("/api/customers")
def get_customers(
    page:  int = 1,
    limit: int = 10,
    db:    Session = Depends(get_db)
):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="page and limit must be positive")

    total  = db.query(Customer).count()
    offset = (page - 1) * limit
    rows   = db.query(Customer).offset(offset).limit(limit).all()

    data = [
        {
            "customer_id": r.customer_id,
            "first_name": r.first_name,
            "last_name": r.last_name,
            "email": r.email,
            "phone": r.phone,
            "address": r.address,
            "date_of_birth": str(r.date_of_birth) if r.date_of_birth else None,
            "account_balance": float(r.account_balance) if r.account_balance else None,
            "created_at": str(r.created_at) if r.created_at else None
        }
        for r in rows
    ]

    return {
        "data": data,
        "total": total,
        "page": page,
        "limit": limit
    }

@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")
    
    return {
        "customer_id": customer.customer_id,
        "first_name": customer.first_name,
        "last_name": customer.last_name,
        "email": customer.email,
        "phone": customer.phone,
        "address": customer.address,
        "date_of_birth": str(customer.date_of_birth) if customer.date_of_birth else None,
        "account_balance": float(customer.account_balance) if customer.account_balance else None,
        "created_at": str(customer.created_at) if customer.created_at else None
    }