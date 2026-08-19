from datetime import date

from fastapi import APIRouter, HTTPException, Depends

from app.models.schemas import TicketCreate, TicketResponse
from app.db.db import get_connection
from app.services.materials import get_material
from app.services.sales_orders import get_open_sales_orders
from app.services.customers import get_customer_summary
from app.services.invoices import get_overdue_invoice_summary
from app.services.tickets import create_ticket
from app.services.auth import UserRole, get_user_role, require_ticket_permission

router = APIRouter()

@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/db-test")
def db_test():
    connection = get_connection()

    cursor = connection.cursor()
    cursor.execute("SELECT CURRENT_USER FROM DUMMY")

    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return {"user": result[0]}


@router.get("/materials/{material_id}/{plant_code}")
def material(material_id: str, plant_code: str):
    result = get_material(material_id, plant_code)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Material not found",
        )

    return result


@router.get("/sales-orders/open")
def open_sales_orders(
    region: str,
    date_from: date,
    date_to: date,
):
    return get_open_sales_orders(
        region,
        date_from,
        date_to,
    )

@router.get("/customers/{customer_id}/summary")
def customer_summary(customer_id: str):
    result = get_customer_summary(customer_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found",
        )

    return result

@router.get("/customers/{customer_id}/overdue-invoices")
def overdue_invoices(customer_id: str):
    result = get_overdue_invoice_summary(customer_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found",
        )

    return result

@router.post("/tickets", response_model=TicketResponse)
def ticket_create(
    ticket: TicketCreate,
    role: UserRole = Depends(get_user_role),
):
    require_ticket_permission(role)

    return create_ticket(ticket, role.value)

