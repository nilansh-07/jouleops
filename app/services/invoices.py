from app.db.db import get_connection
from app.models.schemas import OverdueInvoiceSummary


def get_overdue_invoice_summary(customer_id: str):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            CUSTOMER_ID,
            COUNT(INVOICE_ID),
            COALESCE(SUM(AMOUNT), 0),
            COALESCE(MAX(DAYS_OVERDUE), 0)
        FROM NORTHWIND.INVOICES
        WHERE CUSTOMER_ID = ?
          AND STATUS = 'OVERDUE'
        GROUP BY CUSTOMER_ID
        """,
        (customer_id,),
    )

    row = cursor.fetchone()

    if row is not None:
        result = OverdueInvoiceSummary(
            customer_id=row[0],
            invoice_count=row[1],
            total_overdue_amount=float(row[2]),
            oldest_days_overdue=row[3],
        )
    else:
        cursor.execute(
            """
            SELECT CUSTOMER_ID
            FROM NORTHWIND.CUSTOMERS
            WHERE CUSTOMER_ID = ?
            """,
            (customer_id,),
        )

        customer = cursor.fetchone()

        if customer is None:
            result = None
        else:
            result = OverdueInvoiceSummary(
                customer_id=customer_id,
                invoice_count=0,
                total_overdue_amount=0.0,
                oldest_days_overdue=0,
            )

    cursor.close()
    connection.close()

    return result