
from math import ceil

from fastapi import APIRouter, HTTPException, Query, status
from sqlmodel import func, select
from models import PaginatedTransactions, PaymentTransaction, PaymentTransactionCreate, Customer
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

@route.get("/transactions/{customer_id}", response_model=PaginatedTransactions)
async def get_customer_transactions(
        customer_id: int, 
        session: SessionDep, 
        current_page: int = Query(0, description="The last page that has been query."), 
        limit: int = Query(10, description="The number of records to get.")
    ):
    skip: int = (current_page) * limit
    customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Custromer doesn´t exists.")
    total = session.exec(
        select(func.count()).select_from(PaymentTransaction)
        .where(PaymentTransaction.customer_id == customer_id)
    ).one()
    query = select(PaymentTransaction).where(
            PaymentTransaction.customer_id == customer_id
        ).offset(skip).limit(limit)
    payment_transactions = session.exec(query)
    total_pages = ceil(total / limit)
    paginatedTransactions = PaginatedTransactions(
            payment_transactions=payment_transactions,
            total_records=total,
            total_pages=total_pages,
            current_page=current_page + 1
        )
    return paginatedTransactions

@route.get("/transaction/{transaction_id}", response_model=PaymentTransaction)
async def get_transaction(transaction_id: int, session: SessionDep):
    payment_transaction = session.get(PaymentTransaction, transaction_id)
    if not payment_transaction:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found.")
    return payment_transaction

