from datetime import date, datetime, timedelta
from decimal import Decimal
from random import Random

from faker import Faker


fake = Faker()
fake.seed_instance(42)
random = Random(42)

PLANT_CODES = [
    "PLT-PUN",
    "PLT-CHN",
    "PLT-HYD",
    "PLT-CBE",
]

REGIONS = [
    "South",
    "West",
    "North",
    "East",
]

CATEGORIES = [
    "Steel",
    "Electrical",
    "Mechanical",
    "Hydraulic",
    "Safety",
]

SOURCE_SYSTEM = "NORTHWIND-ERP"

TODAY = date.today()
NOW = datetime.now()


def sql_string(value):
    value = str(value).replace("'", "''")
    return f"'{value}'"


def sql_decimal(value):
    return f"{Decimal(value):.2f}"


def sql_date(value):
    return f"'{value.isoformat()}'"


def sql_timestamp(value):
    return f"'{value.strftime('%Y-%m-%d %H:%M:%S')}'"


def generate_materials():
    materials = []

    for number in range(1, 500):
        category = random.choice(CATEGORIES)

        materials.append(
            {
                "material_id": f"MAT-{number:04d}",
                "description": f"{category} component {number}",
                "category": category,
                "unit_price": Decimal(random.randint(500, 50000)),
                "stock_qty": random.randint(10, 500),
                "safety_stock": random.randint(20, 150),
                "plant_code": random.choice(PLANT_CODES),
            }
        )

    # Required Ramesh demo material.
    materials.append(
        {
            "material_id": "MAT-1023",
            "description": "Steel Coil",
            "category": "Steel",
            "unit_price": Decimal("45000.00"),
            "stock_qty": 12,
            "safety_stock": 50,
            "plant_code": "PLT-PUN",
        }
    )

    return materials


def generate_customers():
    customers = []

    for number in range(1, 100):
        customers.append(
            {
                "customer_id": f"C-{number:03d}",
                "name": fake.company(),
                "region": random.choice(REGIONS),
                "credit_limit": Decimal(random.randint(100000, 5000000)),
                "outstanding_amount": Decimal("0.00"),
            }
        )

    # Required Anil demo customer.
    customers.append(
        {
            "customer_id": "C-501",
            "name": "NorthWind Strategic Customer",
            "region": "South",
            "credit_limit": Decimal("1000000.00"),
            "outstanding_amount": Decimal("0.00"),
        }
    )

    return customers


def generate_invoices(customers):
    invoices = []

    outstanding = {
        customer["customer_id"]: Decimal("0.00")
        for customer in customers
    }

    for number in range(1, 401):
        customer = random.choice(customers)

        days_overdue = random.randint(0, 120)
        amount = Decimal(random.randint(10000, 250000))

        due_date = TODAY - timedelta(days=days_overdue)
        status = "OVERDUE" if days_overdue > 0 else "PAID"

        invoice = {
            "invoice_id": f"INV-{number:04d}",
            "customer_id": customer["customer_id"],
            "amount": amount,
            "due_date": due_date,
            "status": status,
            "days_overdue": days_overdue,
        }

        invoices.append(invoice)

        if status == "OVERDUE":
            outstanding[customer["customer_id"]] += amount

    # Replace the first three generated invoices with
    # controlled invoices for C-501.
    controlled_invoices = [
        {
            "invoice_id": "INV-0001",
            "customer_id": "C-501",
            "amount": Decimal("180000.00"),
            "due_date": TODAY - timedelta(days=95),
            "status": "OVERDUE",
            "days_overdue": 95,
        },
        {
            "invoice_id": "INV-0002",
            "customer_id": "C-501",
            "amount": Decimal("120000.00"),
            "due_date": TODAY - timedelta(days=72),
            "status": "OVERDUE",
            "days_overdue": 72,
        },
        {
            "invoice_id": "INV-0003",
            "customer_id": "C-501",
            "amount": Decimal("50000.00"),
            "due_date": TODAY - timedelta(days=35),
            "status": "OVERDUE",
            "days_overdue": 35,
        },
    ]

    for index, invoice in enumerate(controlled_invoices):
        old_invoice = invoices[index]

        if old_invoice["status"] == "OVERDUE":
            outstanding[old_invoice["customer_id"]] -= old_invoice["amount"]

        invoices[index] = invoice
        outstanding["C-501"] += invoice["amount"]

    for customer in customers:
        customer["outstanding_amount"] = outstanding[
            customer["customer_id"]
        ]

    return invoices


def generate_sales_orders(customers, materials):
    orders = []

    for number in range(1, 801):
        customer = random.choice(customers)
        material = random.choice(materials)

        created_on = NOW - timedelta(days=random.randint(0, 60))

        orders.append(
            {
                "order_id": f"SO-{number:04d}",
                "customer_id": customer["customer_id"],
                "material_id": material["material_id"],
                "qty": random.randint(1, 100),
                "status": random.choice(
                    ["OPEN", "OPEN", "OPEN", "CLOSED"]
                ),
                "created_on": created_on,
                "region": customer["region"],
            }
        )

    # Required Priya demo records.
    last_monday = TODAY - timedelta(days=TODAY.weekday() + 7)

    south_customers = [
        customer
        for customer in customers
        if customer["region"] == "South"
    ]

    for index in range(5):
        customer = south_customers[index % len(south_customers)]
        material = materials[index]

        order_date = last_monday + timedelta(days=index % 3)

        orders[index].update(
            {
                "customer_id": customer["customer_id"],
                "material_id": material["material_id"],
                "qty": 20 + index * 5,
                "status": "OPEN",
                "created_on": datetime.combine(
                    order_date,
                    datetime.min.time(),
                ),
                "region": "South",
            }
        )

    return orders


def build_material_sql(materials):
    statements = ["-- MATERIALS"]

    for material in materials:
        statements.append(
            f"""
INSERT INTO MATERIALS (
    MATERIAL_ID,
    DESCRIPTION,
    CATEGORY,
    UNIT_PRICE,
    STOCK_QTY,
    SAFETY_STOCK,
    PLANT_CODE,
    CREATED_ON,
    UPDATED_ON,
    SOURCE_SYSTEM
)
VALUES (
    {sql_string(material["material_id"])},
    {sql_string(material["description"])},
    {sql_string(material["category"])},
    {sql_decimal(material["unit_price"])},
    {material["stock_qty"]},
    {material["safety_stock"]},
    {sql_string(material["plant_code"])},
    {sql_timestamp(NOW)},
    {sql_timestamp(NOW)},
    {sql_string(SOURCE_SYSTEM)}
);
""".strip()
        )

    return statements


def build_customer_sql(customers):
    statements = ["-- CUSTOMERS"]

    for customer in customers:
        statements.append(
            f"""
INSERT INTO CUSTOMERS (
    CUSTOMER_ID,
    NAME,
    REGION,
    CREDIT_LIMIT,
    OUTSTANDING_AMOUNT,
    CREATED_ON,
    UPDATED_ON,
    SOURCE_SYSTEM
)
VALUES (
    {sql_string(customer["customer_id"])},
    {sql_string(customer["name"])},
    {sql_string(customer["region"])},
    {sql_decimal(customer["credit_limit"])},
    {sql_decimal(customer["outstanding_amount"])},
    {sql_timestamp(NOW)},
    {sql_timestamp(NOW)},
    {sql_string(SOURCE_SYSTEM)}
);
""".strip()
        )

    return statements


def build_order_sql(orders):
    statements = ["-- SALES_ORDERS"]

    for order in orders:
        statements.append(
            f"""
INSERT INTO SALES_ORDERS (
    ORDER_ID,
    CUSTOMER_ID,
    MATERIAL_ID,
    QTY,
    STATUS,
    CREATED_ON,
    REGION,
    UPDATED_ON,
    SOURCE_SYSTEM
)
VALUES (
    {sql_string(order["order_id"])},
    {sql_string(order["customer_id"])},
    {sql_string(order["material_id"])},
    {order["qty"]},
    {sql_string(order["status"])},
    {sql_timestamp(order["created_on"])},
    {sql_string(order["region"])},
    {sql_timestamp(NOW)},
    {sql_string(SOURCE_SYSTEM)}
);
""".strip()
        )

    return statements


def build_invoice_sql(invoices):
    statements = ["-- INVOICES"]

    for invoice in invoices:
        statements.append(
            f"""
INSERT INTO INVOICES (
    INVOICE_ID,
    CUSTOMER_ID,
    AMOUNT,
    DUE_DATE,
    STATUS,
    DAYS_OVERDUE,
    CREATED_ON,
    UPDATED_ON,
    SOURCE_SYSTEM
)
VALUES (
    {sql_string(invoice["invoice_id"])},
    {sql_string(invoice["customer_id"])},
    {sql_decimal(invoice["amount"])},
    {sql_date(invoice["due_date"])},
    {sql_string(invoice["status"])},
    {invoice["days_overdue"]},
    {sql_timestamp(NOW)},
    {sql_timestamp(NOW)},
    {sql_string(SOURCE_SYSTEM)}
);
""".strip()
        )

    return statements


def main():
    materials = generate_materials()
    customers = generate_customers()
    invoices = generate_invoices(customers)
    orders = generate_sales_orders(customers, materials)

    statements = [
        "SET SCHEMA NORTHWIND;",
        "",
        *build_material_sql(materials),
        "",
        *build_customer_sql(customers),
        "",
        *build_order_sql(orders),
        "",
        *build_invoice_sql(invoices),
    ]

    output_file = "sql/02_seed.sql"

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("\n\n".join(statements))

    print("Seed file generated successfully.")
    print(f"File: {output_file}")
    print(f"Materials: {len(materials)}")
    print(f"Customers: {len(customers)}")
    print(f"Invoices: {len(invoices)}")
    print(f"Sales orders: {len(orders)}")


if __name__ == "__main__":
    main()