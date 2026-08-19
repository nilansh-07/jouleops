from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="JouleOps API",
    description=(
        "REST API for the JouleOps plant operations assistant. "
        "Provides customer, material, sales order, invoice, "
        "and maintenance ticket operations."
    ),
    version="1.0.0",
)

app.include_router(router)