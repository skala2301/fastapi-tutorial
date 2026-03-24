from fastapi import FastAPI, HTTPException, status
from models import Invoice, Transaction, Customer, CustomerCreate, CustomerUpdate
from db import SessionDep, create_db_and_tables
from sqlmodel import select


app = FastAPI(lifespan=create_db_and_tables)

table_customer: list[Customer] = []


@app.get("/")
async def home():
    return {
        "status":
        "ok"
    }

@app.get(
    "/customers", 
    response_model=list[Customer]
)
async def get_customers(session: SessionDep):
    return session.exec(select(Customer)).all()

@app.get(
    "/customers/{customer_id}", 
    response_model=Customer | None
)
async def get_customers_by_id(customer_id: int, session: SessionDep):
    customer: Customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    return customer

@app.patch(
    "/customers/{customer_id}", 
    response_model=Customer | None, 
    status_code=status.HTTP_201_CREATED
)
async def update_customers(customer_id: int, customer_data: CustomerUpdate, session: SessionDep):
    customer: Customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    customer_dumped = customer_data.model_dump(exclude_unset=True)
    customer.sqlmodel_update(customer_dumped)
    session.add(customer)
    session.commit()
    session.refresh(customer)
    return customer

@app.delete("/customers/{customer_id}")
async def delete_customers_by_id(customer_id: int, session: SessionDep):
    customer: Customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    session.delete(customer)
    session.commit()
    return {"ok": True}

@app.post("/customers", response_model=Customer)
async def create_customer(customer: CustomerCreate, session: SessionDep):
    validated_customer = Customer.model_validate(customer.model_dump())
    session.add(validated_customer)
    session.commit()
    session.refresh(validated_customer)
    return validated_customer

@app.post("/transactions")
async def create_transaction(transaction: Transaction):
    return transaction

@app.post("/invoices")
async def create_invoice(invoice: Invoice):
    return invoice

