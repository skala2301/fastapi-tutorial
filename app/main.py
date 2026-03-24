from fastapi import FastAPI
from db import create_db_and_tables

from app.routes.customers import route as route_customer
from app.routes.transactions import route as route_transaction
from app.routes.invoices import route as route_invoices


routes = [route_customer, route_transaction, route_invoices]

app = FastAPI(lifespan=create_db_and_tables)





@app.get("/")
async def home():
    return {
        "status":
        "ok"
    }

for route in routes:
    app.include_router(route)
