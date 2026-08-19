from datetime import date
from pydantic import BaseModel

class Material(BaseModel):
    material_id: str
    description: str
    category: str
    unit_price: float
    stock_qty: int
    safety_stock: int
    plant_code: str

class SalesOrder(BaseModel):
    order_id: str
    customer_id: str
    customer_name: str
    material_id: str
    qty: int
    status: str
    created_on: date
    region: str
    unit_price: float
    total_value: float


class CustomerOrders(BaseModel):
    customer_id: str
    customer_name: str
    order_count: int
    total_value: float
    orders: list[SalesOrder]

class CustomerSummary(BaseModel):
    customer_id: str
    name: str
    region: str
    credit_limit: float
    outstanding_amount: float
    overdue_invoice_count: int
    total_overdue_amount: float
    oldest_days_overdue: int

class OverdueInvoiceSummary(BaseModel):
    customer_id: str
    invoice_count: int
    total_overdue_amount: float
    oldest_days_overdue: int

class TicketCreate(BaseModel):
    material_id: str
    plant_code: str
    priority: str
    assigned_team: str
    description: str


class TicketResponse(BaseModel):
    ticket_id: str
    material_id: str
    plant_code: str
    priority: str
    assigned_team: str
    description: str
    status: str
    created_by_role: str