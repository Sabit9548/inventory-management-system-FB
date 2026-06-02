import os

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import models, schemas  # noqa: F401  (models imported so tables register)
from .crud import get_dashboard_stats
from .database import Base, engine, get_db
from .routers import customers, orders, products

app = FastAPI(title="Inventory & Order Management API", version="1.0.0")


@app.on_event("startup")
def on_startup():
    # Create tables on startup (simple approach; for prod use migrations)
    Base.metadata.create_all(bind=engine)

origins = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(customers.router)
app.include_router(orders.router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}


@app.get("/dashboard", response_model=schemas.DashboardStats, tags=["dashboard"])
def dashboard(db: Session = Depends(get_db)):
    return get_dashboard_stats(db)
