from datetime import date, datetime, time, timedelta

from app.db.db import get_connection
from app.models.schemas import CustomerOrders, SalesOrder

def get_open_sales_orders(
    region: str,
    date_from: date,
    date_to: date,
):
    connection = get_connection()
    cursor = connection.cursor()

    start_datetime = datetime.combine(date_from, time.min)
    end_datetime = datetime.combine(
        date_to + timedelta(days=1),
        time.min,
    )

    cursor.execute(
        """
        SELECT
            SO.ORDER_ID,
            SO.CUSTOMER_ID,
            C.NAME,
            SO.MATERIAL_ID,
            SO.QTY,
            SO.STATUS,
            SO.CREATED_ON,
            SO.REGION,
            M.UNIT_PRICE
        FROM NORTHWIND.SALES_ORDERS SO
        JOIN NORTHWIND.CUSTOMERS C
            ON SO.CUSTOMER_ID = C.CUSTOMER_ID
        JOIN NORTHWIND.MATERIALS M
            ON SO.MATERIAL_ID = M.MATERIAL_ID
        WHERE SO.REGION = ?
          AND SO.STATUS = 'OPEN'
          AND SO.CREATED_ON >= ?
          AND SO.CREATED_ON < ?
        ORDER BY C.NAME, SO.CREATED_ON
        """,
        (
            region,
            start_datetime,
            end_datetime,
        ),
    )

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    grouped = {}

    for row in rows:
        order = SalesOrder(
            order_id=row[0],
            customer_id=row[1],
            customer_name=row[2],
            material_id=row[3],
            qty=row[4],
            status=row[5],
            created_on=row[6].date(),
            region=row[7],
            unit_price=float(row[8]),
            total_value=float(row[4] * row[8]),
        )

        if order.customer_id not in grouped:
            grouped[order.customer_id] = CustomerOrders(
                customer_id=order.customer_id,
                customer_name=order.customer_name,
                order_count=0,
                total_value=0.0,
                orders=[],
            )

        grouped[order.customer_id].orders.append(order)
        grouped[order.customer_id].order_count += 1
        grouped[order.customer_id].total_value += order.total_value

    return list(grouped.values())