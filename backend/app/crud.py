from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from . import models, schemas

LOW_STOCK_THRESHOLD = 10


# ---------- Products ----------
def create_product(db: Session, data: schemas.ProductCreate) -> models.Product:
    if db.query(models.Product).filter(models.Product.sku == data.sku).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "SKU already exists")
    product = models.Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_products(db: Session):
    return db.query(models.Product).order_by(models.Product.id).all()


def get_product(db: Session, product_id: int) -> models.Product:
    product = db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")
    return product


def update_product(db: Session, product_id: int, data: schemas.ProductUpdate):
    product = get_product(db, product_id)
    payload = data.model_dump(exclude_unset=True)
    new_sku = payload.get("sku")
    if new_sku and new_sku != product.sku:
        if db.query(models.Product).filter(models.Product.sku == new_sku).first():
            raise HTTPException(status.HTTP_409_CONFLICT, "SKU already exists")
    for key, value in payload.items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int):
    product = get_product(db, product_id)
    db.delete(product)
    db.commit()


# ---------- Customers ----------
def create_customer(db: Session, data: schemas.CustomerCreate) -> models.Customer:
    if db.query(models.Customer).filter(models.Customer.email == data.email).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already exists")
    customer = models.Customer(**data.model_dump())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def get_customers(db: Session):
    return db.query(models.Customer).order_by(models.Customer.id).all()


def get_customer(db: Session, customer_id: int) -> models.Customer:
    customer = db.get(models.Customer, customer_id)
    if not customer:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Customer not found")
    return customer


def delete_customer(db: Session, customer_id: int):
    customer = get_customer(db, customer_id)
    db.delete(customer)
    db.commit()


# ---------- Orders ----------
def create_order(db: Session, data: schemas.OrderCreate) -> models.Order:
    get_customer(db, data.customer_id)  # validates customer exists

    total = 0.0
    order_items = []
    for item in data.items:
        product = get_product(db, item.product_id)
        if product.quantity < item.quantity:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"Insufficient stock for product '{product.name}' "
                f"(available: {product.quantity}, requested: {item.quantity})",
            )
        product.quantity -= item.quantity
        total += product.price * item.quantity
        order_items.append(
            models.OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                unit_price=product.price,
            )
        )

    order = models.Order(
        customer_id=data.customer_id, total_amount=total, items=order_items
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def get_orders(db: Session):
    return db.query(models.Order).order_by(models.Order.id).all()


def get_order(db: Session, order_id: int) -> models.Order:
    order = db.get(models.Order, order_id)
    if not order:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Order not found")
    return order


def delete_order(db: Session, order_id: int):
    order = get_order(db, order_id)
    db.delete(order)
    db.commit()


# ---------- Dashboard ----------
def get_dashboard_stats(db: Session) -> schemas.DashboardStats:
    return schemas.DashboardStats(
        total_products=db.query(models.Product).count(),
        total_customers=db.query(models.Customer).count(),
        total_orders=db.query(models.Order).count(),
        low_stock_products=db.query(models.Product)
        .filter(models.Product.quantity < LOW_STOCK_THRESHOLD)
        .count(),
    )
