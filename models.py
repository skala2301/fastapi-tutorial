from pydantic import BaseModel, EmailStr
from sqlmodel import SQLModel, Field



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

class Transaction(BaseModel):
    id: int
    amount: int
    description: str | None


class Invoice(BaseModel):
    id: int
    customer: Customer
    transactions: list[Transaction]
    total_ammount: int

    @property
    def total_ammount(self):
        return sum(transaction.amount for transaction in self.transactions)
    