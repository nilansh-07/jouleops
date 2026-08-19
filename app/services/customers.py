from app.db.db import get_connection
from app.models.schemas import CustomerSummary


def get_customer_summary(customer_id: str):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            C.CUSTOMER_ID,
            C.NAME,
            C.REGION,
            C.CREDIT_LIMIT,
            C.OUTSTANDING_AMOUNT,
            COUNT(I.INVOICE_ID),
            COALESCE(SUM(I.AMOUNT), 0),
            COALESCE(MAX(I.DAYS_OVERDUE), 0)
        FROM NORTHWIND.CUSTOMERS C
        LEFT JOIN NORTHWIND.INVOICES I
            ON C.CUSTOMER_ID = I.CUSTOMER_ID
           AND I.STATUS = 'OVERDUE'
        WHERE C.CUSTOMER_ID = ?
        GROUP BY
            C.CUSTOMER_ID,
            C.NAME,
            C.REGION,
            C.CREDIT_LIMIT,
            C.OUTSTANDING_AMOUNT
        """,
        (customer_id,),
    )

    row = cursor.fetchone()

    cursor.close()
    connection.close()

    if row is None:
        return None

    return CustomerSummary(
        customer_id=row[0],
        name=row[1],
        region=row[2],
        credit_limit=float(row[3]),
        outstanding_amount=float(row[4]),
        overdue_invoice_count=row[5],
        total_overdue_amount=float(row[6]),
        oldest_days_overdue=row[7],
    )