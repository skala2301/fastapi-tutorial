from pydantic import BaseModel, EmailStr, field_validator
from sqlmodel import SQLModel, Field, Relationship
from enum import Enum

class StatusEnum(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class PlanBase(SQLModel):
    name: str = Field(default=None)
    price: int = Field(default=None)
    description: str = Field(default=None)

class PlanCreate(PlanBase):
    pass


class CustomerPlan(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    customer_id: int = Field(foreign_key="customer.id")
    plan_id: int = Field(foreign_key="plan.id")
    status: StatusEnum = Field(default=StatusEnum.ACTIVE)

class Plan(PlanBase, table=True):
    id: int = Field(default=None, primary_key=True)
    customers: list["Customer"] = Relationship(back_populates="plans", link_model=CustomerPlan)



class CustomerBase(SQLModel):
    name: str = Field(default=None)
    description: str | None = Field(default=None)
    email: EmailStr = Field(default=None)
    age: int = Field(default=None)
    @field_validator('age')
    @classmethod
    def validate_age(cls, value):
        if value < 18:
            raise ValueError("Age is not valid, your age should be at least 18 to create an account.")
        return value

class CustomerUpdate(CustomerBase):
    pass

class CustomerCreate(CustomerBase):
    pass

class Customer(CustomerBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    payment_transactions: list["PaymentTransaction"] = Relationship(back_populates="customer")
    plans: list[Plan] = Relationship(back_populates="customers", link_model=CustomerPlan)


class PaymentTransactionBase(SQLModel):
    amount: int = Field(default=None)
    description: str | None = Field(default=None)


class PaymentTransactionCreate(PaymentTransactionBase):
    pass

class PaymentTransaction(PaymentTransactionBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    customer_id: int | None = Field(default=None, foreign_key="customer.id")
    customer: Customer | None = Relationship(back_populates="payment_transactions")

class PaginatedTransactions(SQLModel):
    payment_transactions: list[PaymentTransaction] = Field(default=[])
    total_records: int = Field(default=0)
    total_pages: int = Field(default=0)
    current_page: int = Field(default=0)

class Invoice(BaseModel):
    id: int
    customer: Customer
    payment_transactions: list[PaymentTransaction]
    total_ammount: int

    @property
    def total_ammount(self):
        return sum(payment_transaction.amount for payment_transaction in self.payment_transactions)
    