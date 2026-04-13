from fastapi import APIRouter, HTTPException, status
from sqlmodel import select
from models import Plan, PlanCreate
from db import SessionDep

route = APIRouter(tags=["plans"])

@route.post("/plans", response_model=Plan)
async def create_plan(plan: PlanCreate, session: SessionDep):
    new_plan: Plan = Plan.model_validate(plan.model_dump())
    if not new_plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    session.add(new_plan)
    session.commit()
    session.refresh(new_plan)
    return new_plan

@route.get("/plans", response_model=list[Plan])
async def subscribe_to_plan(session: SessionDep):
    return session.exec(select(Plan)).all()
    
    
