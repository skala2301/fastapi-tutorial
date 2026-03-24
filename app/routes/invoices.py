from fastapi import APIRouter
from models import Invoice


route = APIRouter(tags=["invoices"])

@route.post("/invoices")
async def create_invoice(invoice: Invoice):
    return invoice