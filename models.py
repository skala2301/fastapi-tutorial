from pydantic import BaseModel, EmailStr
from sqlmodel import SQLModel, Field, Relationship



class CustomerBase(SQLModel):
    name: str = Field(default=None)
    description: str | None = Field(default=None)
    email: EmailStr = Field(default=None)
    age: int = Field(default=None)

class CustomerUpdate(CustomerBase):
    pass

class CustomerCreate(CustomerBase):
    pass

class Customer(CustomerBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    payment_transactions: list["PaymentTransaction"] = Relationship(back_populates="customer")


class PaymentTransactionBase(SQLModel):
    amount: int = Field(default=None)
    description: str | None = Field(default=None)


class PaymentTransactionCreate(PaymentTransactionBase):
    pass

class PaymentTransaction(PaymentTransactionBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    customer_id: int | None = Field(default=None, foreign_key="customer.id")
    customer: Customer | None = Relationship(back_populates="payment_transactions")


class Invoice(BaseModel):
    id: int
    customer: Customer
    payment_transactions: list[PaymentTransaction]
    total_ammount: int

    @property
    def total_ammount(self):
        return sum(payment_transaction.amount for payment_transaction in self.payment_transactions)
    