from mcp.server.fastmcp import FastMCP
from datetime import date
from app.services.customers import get_customer_summary
from app.services.materials import get_material
from app.services.sales_orders import get_open_sales_orders
from app.services.invoices import get_overdue_invoice_summary
from app.services.tickets import create_ticket
from app.models.schemas import TicketCreate


mcp = FastMCP(
    "JouleOps MCP",
    stateless_http=True,
    json_response=True,
    host="127.0.0.1",
    port=8001,
)


@mcp.tool()
def get_customer_summary_tool(customer_id: str) -> dict:
    """Get customer information and summary."""

    result = get_customer_summary(customer_id)

    if result is None:
        return {"error": "Customer not found"}

    return result


@mcp.tool()
def get_material_details(
    material_id: str,
    plant_code: str,
) -> dict:
    """Get material stock, safety stock, pricing and plant information."""

    result = get_material(material_id, plant_code)

    if result is None:
        return {"error": "Material not found"}

    return result


@mcp.tool()
def get_open_sales_orders_tool(
    region: str,
    date_from: date,
    date_to: date,
) -> list:
    """Get open sales orders for a region within a date range."""

    result = get_open_sales_orders(
        region,
        date_from,
        date_to,
    )

    return result or []


@mcp.tool()
def summarize_overdue_invoices(
    customer_id: str,
) -> dict:
    """Get an overdue invoice summary for a customer."""

    result = get_overdue_invoice_summary(customer_id)

    if result is None:
        return {"error": "Customer not found"}

    return result


@mcp.tool()
def create_maintenance_ticket(
    material_id: str,
    plant_code: str,
    priority: str,
    assigned_team: str,
    description: str,
) -> dict:
    """Create a maintenance ticket for a material at a plant."""

    ticket = TicketCreate(
        material_id=material_id,
        plant_code=plant_code,
        priority=priority,
        assigned_team=assigned_team,
        description=description,
    )

    result = create_ticket(
        ticket=ticket,
        user_role="MCP",
    )

    return result.model_dump()


if __name__ == "__main__":
    mcp.run(transport="streamable-http")