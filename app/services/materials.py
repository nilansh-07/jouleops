from app.db.db import get_connection
from app.models.schemas import Material

def get_material(material_id: str, plant_code: str):
    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            MATERIAL_ID,
            DESCRIPTION,
            CATEGORY,
            UNIT_PRICE,
            STOCK_QTY,
            SAFETY_STOCK,
            PLANT_CODE
        FROM NORTHWIND.MATERIALS
        WHERE MATERIAL_ID = ?
          AND PLANT_CODE = ?
        """,
        (material_id, plant_code),
    )

    row = cursor.fetchone()

    cursor.close()
    connection.close()

    if row is None:
        return None

    return Material(
        material_id=row[0],
        description=row[1],
        category=row[2],
        unit_price=float(row[3]),
        stock_qty=row[4],
        safety_stock=row[5],
        plant_code=row[6],
    )