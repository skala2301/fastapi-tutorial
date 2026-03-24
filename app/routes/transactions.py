
from fastapi import APIRouter, HTTPException, status
from models import PaymentTransaction, PaymentTransactionCreate, Customer
from db import SessionDep


route = APIRouter(tags=["transactions"])

@route.post("/transactions/{customer_id}", status_code=status.HTTP_201_CREATED)
async def create_transaction(customer_id: int, payment_transaction: PaymentTransactionCreate, session: SessionDep):
    customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Custromer doesn´t exists.")
    validated_payment_transaction: PaymentTransaction = PaymentTransaction.model_validate(payment_transaction.model_dump())
    customer.payment_transactions.append(validated_payment_transaction)
    session.add(customer)
    session.commit()
    session.refresh(validated_payment_transaction)
    return payment_transaction

@route.get("/transactions/{customer_id}", response_model=list[PaymentTransaction])
async def get_customer_transactions(customer_id: int, session: SessionDep):
    customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Custromer doesn´t exists.")
    payment_transactions = customer.payment_transactions
    return payment_transactions

@route.get("/transaction/{transaction_id}", response_model=PaymentTransaction)
async def get_transaction(transaction_id: int, session: SessionDep):
    payment_transaction = session.get(PaymentTransaction, transaction_id)
    if not payment_transaction:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    return payment_transaction

