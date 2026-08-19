from uuid import uuid4
from fastapi import HTTPException

from app.db.db import get_connection
from app.models.schemas import TicketCreate, TicketResponse

def create_ticket(ticket: TicketCreate, user_role: str):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Verify that the material exists at the requested plant.
        cursor.execute(
            """
            SELECT MATERIAL_ID
            FROM NORTHWIND.MATERIALS
            WHERE MATERIAL_ID = ?
              AND PLANT_CODE = ?
            """,
            (ticket.material_id, ticket.plant_code),
        )

        material = cursor.fetchone()

        if material is None:
            raise HTTPException(
            status_code=404,
            detail="Material not found for the given plant",
            )

        ticket_id = f"TKT-{uuid4().hex[:8].upper()}"
        log_id = f"LOG-{uuid4().hex[:8].upper()}"

        cursor.execute(
            """
            INSERT INTO NORTHWIND.TICKETS (
                TICKET_ID,
                EQUIPMENT_ID,
                MATERIAL_ID,
                PRIORITY,
                ASSIGNED_TEAM,
                DESCRIPTION,
                STATUS,
                CREATED_ON,
                CREATED_BY_ROLE,
                UPDATED_ON,
                SOURCE_SYSTEM
            )
            VALUES (
                ?, NULL, ?, ?, ?, ?, ?,
                CURRENT_TIMESTAMP, ?, CURRENT_TIMESTAMP, ?
            )
            """,
            (
                ticket_id,
                ticket.material_id,
                ticket.priority,
                ticket.assigned_team,
                ticket.description,
                "OPEN",
                user_role,
                "JOULEOPS-API",
            ),
        )

        cursor.execute(
            """
            INSERT INTO NORTHWIND.AUDIT_LOG (
                LOG_ID,
                TS,
                USER_ROLE,
                TOOL_NAME,
                PARAMS_MASKED,
                OUTCOME
            )
            VALUES (
                ?, CURRENT_TIMESTAMP, ?, ?, ?, ?
            )
            """,
            (
                log_id,
                user_role,
                "create_ticket",
                f"material_id={ticket.material_id}, "
                f"plant_code={ticket.plant_code}, "
                f"priority={ticket.priority}, "
                f"assigned_team={ticket.assigned_team}",
                "SUCCESS",
            ),
        )

        connection.commit()

        return TicketResponse(
            ticket_id=ticket_id,
            material_id=ticket.material_id,
            plant_code=ticket.plant_code,
            priority=ticket.priority,
            assigned_team=ticket.assigned_team,
            description=ticket.description,
            status="OPEN",
            created_by_role=user_role,
        )

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()