from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    phone = Column(String(20), default="")
    password_hash = Column(String(255), nullable=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    addresses = relationship("Address", cascade="all, delete-orphan")

class Address(Base):
    __tablename__ = "addresses"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    label = Column(String(30), default="Home")
    line1 = Column(String(255), nullable=False)
    city = Column(String(80), nullable=False)
    pincode = Column(String(10), nullable=False)
    phone = Column(String(20), default="")

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False, index=True)
    category = Column(String(60), index=True, nullable=False)
    price = Column(Float, nullable=False)
    unit = Column(String(30), default="1 pc")
    stock = Column(Integer, default=0)
    image = Column(String(255), default="🛒")
    description = Column(Text, default="")

class CartItem(Base):
    __tablename__ = "cart_items"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    qty = Column(Integer, default=1)
    product = relationship("Product")

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    total = Column(Float, nullable=False)
    subtotal = Column(Float, nullable=False, default=0)
    delivery_fee = Column(Float, nullable=False, default=0)
    discount_amount = Column(Float, nullable=False, default=0)
    coupon_code = Column(String(40), nullable=False, default="")
    status = Column(String(30), default="Placed")
    payment_method = Column(String(20), default="COD")
    payment_status = Column(String(20), default="Pending")
    payment_ref = Column(String(60), default="")
    address_text = Column(String(400), default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    items = relationship("OrderItem", cascade="all, delete-orphan")
    user = relationship("User")

class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"), index=True)
    product_id = Column(Integer)
    name = Column(String(120))
    price = Column(Float)
    qty = Column(Integer)
