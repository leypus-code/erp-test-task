import os
from decimal import Decimal
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    Text,
    func,
    select,
)
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from sqlalchemy import create_engine


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@db:5432/testdb",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(
        BigInteger, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=True
    )
    created_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    category_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False
    )
    stock_qty: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    client_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("clients.id", ondelete="RESTRICT"), nullable=False)
    created_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())
    status: Mapped[str] = mapped_column(Text, nullable=False, default="draft")


class OrderItem(Base):
    __tablename__ = "order_items"

    order_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("orders.id", ondelete="CASCADE"), primary_key=True)
    product_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("products.id", ondelete="RESTRICT"), primary_key=True
    )
    qty: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped["DateTime"] = mapped_column(DateTime(timezone=True), server_default=func.now())


app = FastAPI(title="ERP Test Task - Add item to order")


class AddItemRequest(BaseModel):
    product_id: int = Field(..., gt=0)
    qty: int = Field(..., gt=0)


class AddItemResponse(BaseModel):
    order_id: int
    product_id: int
    new_qty: int
    stock_remaining: int


@app.get("/health")
def health():
    # Проверка соединения к БД
    try:
        with engine.connect() as conn:
            conn.execute(select(1))
    except Exception:
        raise HTTPException(status_code=503, detail="DB_UNAVAILABLE")
    return {"status": "ok"}


@app.post("/orders/{order_id}/items", response_model=AddItemResponse)
def add_item_to_order(order_id: int, body: AddItemRequest):
    with SessionLocal() as db:
        with db.begin():
            order = db.get(Order, order_id)
            if not order:
                raise HTTPException(status_code=404, detail="ORDER_NOT_FOUND")

            # Лочим товар для корректной работы при конкуренции (остатки)
            product = db.execute(
                select(Product).where(Product.id == body.product_id).with_for_update()
            ).scalar_one_or_none()

            if not product:
                raise HTTPException(status_code=404, detail="PRODUCT_NOT_FOUND")

            if product.stock_qty < body.qty:
                raise HTTPException(
                    status_code=409,
                    detail={"code": "OUT_OF_STOCK", "available": int(product.stock_qty)},
                )

            # Списываем доступный остаток (как резерв под заказ)
            product.stock_qty -= body.qty

            insert_stmt = pg_insert(OrderItem).values(
                order_id=order_id,
                product_id=body.product_id,
                qty=body.qty,
                unit_price=product.price,  # фиксируем цену на момент добавления
            )

            # Если позиция уже есть — увеличиваем qty, не создаём новую строку
            upsert_stmt = insert_stmt.on_conflict_do_update(
                index_elements=[OrderItem.order_id, OrderItem.product_id],
                set_={"qty": OrderItem.qty + insert_stmt.excluded.qty},
            ).returning(OrderItem.qty)

            new_qty = db.execute(upsert_stmt).scalar_one()

        return AddItemResponse(
            order_id=order_id,
            product_id=body.product_id,
            new_qty=int(new_qty),
            stock_remaining=int(product.stock_qty),
        )
