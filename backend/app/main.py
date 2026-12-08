import os
import re
from datetime import datetime, timedelta
from typing import Optional
import bcrypt
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from jose import jwt, JWTError
from pydantic import BaseModel
from sqlalchemy import inspect
from sqlalchemy.orm import Session
from . import models as m
from .database import Base, engine, get_db
from .recipes import RECIPES

SECRET = os.getenv("SECRET_KEY", "dev-secret-change-me")
STATUSES = ["Placed", "Packed", "Out for Delivery", "Delivered", "Cancelled"]
Base.metadata.create_all(engine)

def migrate_schema():
    additions = {
        "addresses": {"phone": "VARCHAR(20) NOT NULL DEFAULT ''"},
        "orders": {
            "subtotal": "FLOAT NOT NULL DEFAULT 0",
            "delivery_fee": "FLOAT NOT NULL DEFAULT 0",
            "discount_amount": "FLOAT NOT NULL DEFAULT 0",
            "coupon_code": "VARCHAR(40) NOT NULL DEFAULT ''",
        },
    }
    with engine.begin() as connection:
        for table, columns in additions.items():
            for name, definition in columns.items():
                existing = {column["name"] for column in inspect(connection).get_columns(table)}
                if name not in existing:
                    connection.exec_driver_sql(
                        f"ALTER TABLE {table} ADD COLUMN {name} {definition}"
                    )

migrate_schema()

app = FastAPI(title="Smart Bazar API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
bearer = HTTPBearer()

# ---------- auth helpers ----------
def hash_pw(p): return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()
def check_pw(p, h): return bcrypt.checkpw(p.encode(), h.encode())
def make_token(uid): return jwt.encode({"sub": str(uid), "exp": datetime.utcnow() + timedelta(hours=12)}, SECRET, "HS256")

def current_user(cred=Depends(bearer), db: Session = Depends(get_db)):
    try:
        uid = int(jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])["sub"])
    except (JWTError, ValueError, KeyError):
        raise HTTPException(401, "Invalid or expired token")
    user = db.get(m.User, uid)
    if not user: raise HTTPException(401, "User not found")
    return user

def admin_user(u=Depends(current_user)):
    if not u.is_admin: raise HTTPException(403, "Admin access required")
    return u

# ---------- serializers ----------
def s_user(u): return dict(id=u.id, name=u.name, email=u.email, phone=u.phone, is_admin=u.is_admin)
def s_prod(p): return dict(id=p.id, name=p.name, category=p.category, price=p.price, unit=p.unit, stock=p.stock, image=p.image, description=p.description)
def s_addr(a): return dict(id=a.id, label=a.label, line1=a.line1, city=a.city, pincode=a.pincode, phone=a.phone or "")
def s_order(o, with_user=False):
    d = dict(id=o.id, total=o.total, subtotal=o.subtotal or o.total,
             delivery_fee=o.delivery_fee or 0, discount_amount=o.discount_amount or 0,
             coupon_code=o.coupon_code or "", status=o.status, payment_method=o.payment_method,
             payment_status=o.payment_status, address=o.address_text,
             created_at=o.created_at.isoformat(),
             items=[dict(name=i.name, price=i.price, qty=i.qty) for i in o.items])
    if with_user: d["customer"] = o.user.name if o.user else ""
    return d

# ---------- schemas ----------
class RegisterIn(BaseModel): name: str; email: str; password: str; phone: str = ""
class LoginIn(BaseModel): email: str; password: str
class ProfileIn(BaseModel): name: str; phone: str = ""
class AddressIn(BaseModel): label: str = "Home"; line1: str; city: str; pincode: str; phone: str
class ProductIn(BaseModel):
    name: str; category: str; price: float; unit: str = "1 pc"; stock: int = 0
    image: str = "🛒"; description: str = ""
class CartIn(BaseModel): product_id: int; qty: int = 1
class QtyIn(BaseModel): qty: int
class OrderIn(BaseModel): address_id: int; payment_method: str = "COD"
class StatusIn(BaseModel): status: str

# ---------- auth ----------
@app.post("/auth/register")
def register(d: RegisterIn, db: Session = Depends(get_db)):
    email = d.email.strip().lower()
    if "@" not in email or len(d.password) < 6:
        raise HTTPException(400, "Enter a valid email and a password of 6+ characters")
    if db.query(m.User).filter_by(email=email).first():
        raise HTTPException(400, "Email already registered")
    u = m.User(name=d.name.strip(), email=email, phone=d.phone, password_hash=hash_pw(d.password))
    db.add(u); db.commit()
    return {"token": make_token(u.id), "user": s_user(u)}

@app.post("/auth/login")
def login(d: LoginIn, db: Session = Depends(get_db)):
    u = db.query(m.User).filter_by(email=d.email.strip().lower()).first()
    if not u or not check_pw(d.password, u.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"token": make_token(u.id), "user": s_user(u)}

@app.get("/auth/me")
def me(u=Depends(current_user)): return s_user(u)

@app.put("/auth/me")
def update_me(d: ProfileIn, u=Depends(current_user), db: Session = Depends(get_db)):
    u.name, u.phone = d.name, d.phone
    db.commit(); return s_user(u)

# ---------- addresses ----------
@app.get("/addresses")
def list_addr(u=Depends(current_user)): return [s_addr(a) for a in u.addresses]

def validated_phone(phone):
    value = phone.strip()
    digits = re.sub(r"\D", "", value)
    if not re.fullmatch(r"\+?[0-9() -]+", value) or not 10 <= len(digits) <= 15:
        raise HTTPException(400, "Enter a valid delivery phone number with 10 to 15 digits")
    return value

@app.post("/addresses")
def add_addr(d: AddressIn, u=Depends(current_user), db: Session = Depends(get_db)):
    data = d.model_dump()
    data["phone"] = validated_phone(data["phone"])
    a = m.Address(user_id=u.id, **data); db.add(a); db.commit(); return s_addr(a)

@app.put("/addresses/{aid}")
def update_addr(aid: int, d: AddressIn, u=Depends(current_user), db: Session = Depends(get_db)):
    a = db.query(m.Address).filter_by(id=aid, user_id=u.id).first()
    if not a: raise HTTPException(404, "Address not found")
    data = d.model_dump()
    data["phone"] = validated_phone(data["phone"])
    for key, value in data.items(): setattr(a, key, value)
    db.commit(); return s_addr(a)

@app.delete("/addresses/{aid}")
def del_addr(aid: int, u=Depends(current_user), db: Session = Depends(get_db)):
    a = db.query(m.Address).filter_by(id=aid, user_id=u.id).first()
    if not a: raise HTTPException(404, "Address not found")
    db.delete(a); db.commit(); return {"ok": True}

# ---------- products ----------
@app.get("/products")
def products(search: str = "", category: str = "", db: Session = Depends(get_db)):
    q = db.query(m.Product)
    if search: q = q.filter(m.Product.name.like(f"%{search}%"))
    if category: q = q.filter(m.Product.category == category)
    return [s_prod(p) for p in q.order_by(m.Product.name).all()]

@app.get("/categories")
def categories(db: Session = Depends(get_db)):
    return sorted({c for (c,) in db.query(m.Product.category).distinct()})

@app.get("/products/{pid}")
def product(pid: int, db: Session = Depends(get_db)):
    p = db.get(m.Product, pid)
    if not p: raise HTTPException(404, "Product not found")
    return s_prod(p)

@app.post("/products")
def create_product(d: ProductIn, _=Depends(admin_user), db: Session = Depends(get_db)):
    p = m.Product(**d.model_dump()); db.add(p); db.commit(); return s_prod(p)

@app.put("/products/{pid}")
def update_product(pid: int, d: ProductIn, _=Depends(admin_user), db: Session = Depends(get_db)):
    p = db.get(m.Product, pid)
    if not p: raise HTTPException(404, "Product not found")
    for k, v in d.model_dump().items(): setattr(p, k, v)
    db.commit(); return s_prod(p)

@app.delete("/products/{pid}")
def delete_product(pid: int, _=Depends(admin_user), db: Session = Depends(get_db)):
    p = db.get(m.Product, pid)
    if not p: raise HTTPException(404, "Product not found")
    db.query(m.CartItem).filter_by(product_id=pid).delete()
    db.delete(p); db.commit(); return {"ok": True}

# ---------- cart ----------
def cart_out(u, db):
    items = db.query(m.CartItem).filter_by(user_id=u.id).all()
    rows = [dict(product=s_prod(i.product), qty=i.qty, subtotal=round(i.product.price * i.qty, 2)) for i in items]
    return dict(items=rows, total=round(sum(r["subtotal"] for r in rows), 2), count=sum(r["qty"] for r in rows))

def checkout_totals(u, db):
    items = db.query(m.CartItem).filter_by(user_id=u.id).all()
    subtotal = round(sum(item.product.price * item.qty for item in items), 2)
    has_previous_order = db.query(m.Order.id).filter(
        m.Order.user_id == u.id,
        m.Order.status != "Cancelled",
    ).first() is not None
    first_order_eligible = not has_previous_order
    discount_amount = round(min(subtotal * 0.1, 100), 2) if first_order_eligible else 0
    delivery_fee = 0 if subtotal >= 299 else 25
    coupon_code = "WELCOME10" if discount_amount else ""
    return {
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "discount_amount": discount_amount,
        "coupon_code": coupon_code,
        "total": round(subtotal + delivery_fee - discount_amount, 2),
        "first_order_eligible": first_order_eligible,
    }

@app.get("/checkout/summary")
def checkout_summary(u=Depends(current_user), db: Session = Depends(get_db)):
    return checkout_totals(u, db)

@app.get("/cart")
def get_cart(u=Depends(current_user), db: Session = Depends(get_db)): return cart_out(u, db)

@app.post("/cart")
def add_cart(d: CartIn, u=Depends(current_user), db: Session = Depends(get_db)):
    p = db.get(m.Product, d.product_id)
    if not p: raise HTTPException(404, "Product not found")
    item = db.query(m.CartItem).filter_by(user_id=u.id, product_id=p.id).first()
    new_qty = (item.qty if item else 0) + d.qty
    if new_qty > p.stock: raise HTTPException(400, f"Only {p.stock} in stock")
    if item: item.qty = new_qty
    else: db.add(m.CartItem(user_id=u.id, product_id=p.id, qty=new_qty))
    db.commit(); return cart_out(u, db)

@app.put("/cart/{pid}")
def set_qty(pid: int, d: QtyIn, u=Depends(current_user), db: Session = Depends(get_db)):
    item = db.query(m.CartItem).filter_by(user_id=u.id, product_id=pid).first()
    if not item: raise HTTPException(404, "Not in cart")
    if d.qty <= 0: db.delete(item)
    elif d.qty > item.product.stock: raise HTTPException(400, f"Only {item.product.stock} in stock")
    else: item.qty = d.qty
    db.commit(); return cart_out(u, db)

@app.delete("/cart/{pid}")
def remove_cart(pid: int, u=Depends(current_user), db: Session = Depends(get_db)):
    db.query(m.CartItem).filter_by(user_id=u.id, product_id=pid).delete()
    db.commit(); return cart_out(u, db)

# ---------- orders & payment ----------
@app.post("/orders")
def place_order(d: OrderIn, u=Depends(current_user), db: Session = Depends(get_db)):
    if d.payment_method not in ("COD", "UPI", "CARD"): raise HTTPException(400, "Invalid payment method")
    addr = db.query(m.Address).filter_by(id=d.address_id, user_id=u.id).first()
    if not addr: raise HTTPException(400, "Choose a delivery address")
    phone = validated_phone(addr.phone or "")
    cart = db.query(m.CartItem).filter_by(user_id=u.id).all()
    if not cart: raise HTTPException(400, "Cart is empty")
    totals = checkout_totals(u, db)
    order = m.Order(
        user_id=u.id,
        total=totals["total"],
        subtotal=totals["subtotal"],
        delivery_fee=totals["delivery_fee"],
        discount_amount=totals["discount_amount"],
        coupon_code=totals["coupon_code"],
        payment_method=d.payment_method,
        address_text=f"{addr.label}: {addr.line1}, {addr.city} - {addr.pincode} · Call: {phone}",
    )
    for c in cart:
        if c.qty > c.product.stock: raise HTTPException(400, f"{c.product.name}: only {c.product.stock} left")
        c.product.stock -= c.qty
        order.items.append(m.OrderItem(product_id=c.product.id, name=c.product.name, price=c.product.price, qty=c.qty))
        db.delete(c)
    db.add(order); db.commit()
    return s_order(order)

@app.post("/orders/{oid}/pay")
def pay(oid: int, u=Depends(current_user), db: Session = Depends(get_db)):
    """Simulated gateway. Replace body with Razorpay/Stripe verification for production."""
    o = db.query(m.Order).filter_by(id=oid, user_id=u.id).first()
    if not o: raise HTTPException(404, "Order not found")
    o.payment_status, o.payment_ref = "Paid", f"SIM{o.id:06d}{int(datetime.utcnow().timestamp()) % 100000}"
    db.commit(); return s_order(o)

@app.get("/orders")
def my_orders(u=Depends(current_user), db: Session = Depends(get_db)):
    return [s_order(o) for o in db.query(m.Order).filter_by(user_id=u.id).order_by(m.Order.id.desc())]

@app.get("/orders/{oid}")
def order_detail(oid: int, u=Depends(current_user), db: Session = Depends(get_db)):
    o = db.query(m.Order).filter_by(id=oid, user_id=u.id).first()
    if not o: raise HTTPException(404, "Order not found")
    return s_order(o)

# ---------- recipes ----------
@app.get("/recipes")
def recipes(): return [dict(name=k, **v) for k, v in RECIPES.items()]

@app.get("/recipes/{name}/products")
def recipe_products(name: str, db: Session = Depends(get_db)):
    r = RECIPES.get(name)
    if not r: raise HTTPException(404, "Recipe not found")
    out = []
    for ing in r["ingredients"]:
        p = db.query(m.Product).filter(m.Product.name.like(f"%{ing}%"), m.Product.stock > 0).first()
        out.append(dict(ingredient=ing, product=s_prod(p) if p else None))
    return out

# ---------- admin ----------
@app.get("/admin/orders")
def admin_orders(_=Depends(admin_user), db: Session = Depends(get_db)):
    return [s_order(o, True) for o in db.query(m.Order).order_by(m.Order.id.desc())]

@app.put("/admin/orders/{oid}/status")
def set_status(oid: int, d: StatusIn, _=Depends(admin_user), db: Session = Depends(get_db)):
    o = db.get(m.Order, oid)
    if not o: raise HTTPException(404, "Order not found")
    if d.status not in STATUSES: raise HTTPException(400, "Invalid status")
    if d.status == "Cancelled" and o.status != "Cancelled":
        for i in o.items:
            p = db.get(m.Product, i.product_id)
            if p: p.stock += i.qty
    o.status = d.status
    if d.status == "Delivered" and o.payment_method == "COD": o.payment_status = "Paid"
    db.commit(); return s_order(o, True)

@app.get("/admin/customers")
def customers(_=Depends(admin_user), db: Session = Depends(get_db)):
    out = []
    for u in db.query(m.User).filter_by(is_admin=False).all():
        os_ = db.query(m.Order).filter(m.Order.user_id == u.id, m.Order.status != "Cancelled").all()
        out.append(dict(id=u.id, name=u.name, email=u.email, phone=u.phone,
                        orders=len(os_), spent=round(sum(o.total for o in os_), 2),
                        joined=u.created_at.date().isoformat()))
    return out

@app.get("/admin/stats")
def stats(_=Depends(admin_user), db: Session = Depends(get_db)):
    orders = db.query(m.Order).all()
    valid = [o for o in orders if o.status != "Cancelled"]
    by_status = {s: sum(1 for o in orders if o.status == s) for s in STATUSES}
    daily = {}
    for i in range(6, -1, -1):
        daily[(datetime.utcnow() - timedelta(days=i)).date().isoformat()] = 0
    top = {}
    for o in valid:
        k = o.created_at.date().isoformat()
        if k in daily: daily[k] += o.total
        for it in o.items: top[it.name] = top.get(it.name, 0) + it.qty
    return dict(revenue=round(sum(o.total for o in valid), 2), orders=len(orders),
                customers=db.query(m.User).filter_by(is_admin=False).count(),
                products=db.query(m.Product).count(), by_status=by_status,
                daily=[dict(date=k, total=round(v, 2)) for k, v in daily.items()],
                top_products=sorted([dict(name=k, qty=v) for k, v in top.items()], key=lambda x: -x["qty"])[:5],
                low_stock=[s_prod(p) for p in db.query(m.Product).filter(m.Product.stock < 10).limit(8)])

@app.get("/")
def root(): return {"app": "Smart Bazar API", "docs": "/docs"}
