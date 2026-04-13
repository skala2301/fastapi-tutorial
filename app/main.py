from fastapi import FastAPI
from db import create_db_and_tables

from app.routes.customers import route as route_customer
from app.routes.transactions import route as route_transaction
from app.routes.invoices import route as route_invoices
from app.routes.plans import route as route_plans

routes = [route_customer, route_transaction, route_invoices, route_plans]

app = FastAPI(lifespan=create_db_and_tables)





@app.get("/")
async def home():
    return {
        "status":
        "ok"
    }

for route in routes:
    app.include_router(route)
