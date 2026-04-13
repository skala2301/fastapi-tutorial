from fastapi import HTTPException, Query, status, APIRouter
from models import Customer, CustomerCreate, CustomerUpdate, Plan, CustomerPlan, StatusEnum
from db import SessionDep
from sqlmodel import col, select

route = APIRouter(tags=["customers"])

@route.get(
    "/customers", 
    response_model=list[Customer]
)
async def get_customers(session: SessionDep):
    return session.exec(select(Customer)).all()

@route.get(
    "/customers/{customer_id}", 
    response_model=Customer | None
)
async def get_customers_by_id(customer_id: int, session: SessionDep):
    customer: Customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    return customer

@route.patch(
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

@route.delete("/customers/{customer_id}")
async def delete_customers_by_id(customer_id: int, session: SessionDep):
    customer: Customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    session.delete(customer)
    session.commit()
    return {"ok": True}

@route.post("/customers", response_model=Customer)
async def create_customer(customer: CustomerCreate, session: SessionDep):
    validated_customer = Customer.model_validate(customer.model_dump(), )
    
    query = select(Customer).where(
            Customer.email == validated_customer.email
        )
    existing_customer = session.exec(query).first()
    if existing_customer:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Another customer already owns this email.")
    session.add(validated_customer)
    session.commit()
    session.refresh(validated_customer)
    return validated_customer


@route.post("/customer/{customer_id}/plan/{plan_id}", response_model=CustomerPlan)
async def add_plan(customer_id: int, plan_id: int, session: SessionDep, plan_status: StatusEnum = Query(StatusEnum.ACTIVE)):
    customer = session.get(Customer, customer_id)
    plan = session.get(Plan, plan_id)
    if not customer or not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer or Plan does not exists.")
    query = select(CustomerPlan).where(
            CustomerPlan.customer_id == customer_id
        ).where(
            CustomerPlan.plan_id == plan_id
        )
    existing_customer_plan = session.exec(query).first()
    if existing_customer_plan:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=f"Customer already owns a {plan.name} plan.")
    new_customer_plan = CustomerPlan(customer_id=customer.id, plan_id=plan.id, status=plan_status)
    session.add(new_customer_plan)
    session.commit()
    session.refresh(new_customer_plan)
    return new_customer_plan

@route.get("/customer/{customer_id}/plans")
async def get_customer_plans(customer_id: int, session: SessionDep, plan_status: StatusEnum = Query(StatusEnum.ACTIVE)):
    customer = session.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer does not exists.")
    customer_plans = session.exec(select(CustomerPlan)
                                  .where(CustomerPlan.customer_id == customer_id)
                                  .where(CustomerPlan.status == plan_status))
    plans_ids = [customer_plan.plan_id for customer_plan in customer_plans]
    plans = session.exec(
        select(Plan).where(col(Plan.id).in_(plans_ids))
    ).all()
    return plans
