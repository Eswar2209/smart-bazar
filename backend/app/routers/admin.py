import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session, joinedload
from ..config import settings
from ..database import get_db
from ..deps import current_admin
from ..models import Product, Outlet, Category, User, Order, OrderItem, CartItem
from ..schemas import ProductIn, OutletIn, StatusIn
from ..services import product_out, outlet_out, order_out, issue_otp, OTP_TTL_AFTER_DISPATCH
from .orders import restore_stock

router = APIRouter(prefix="/api/admin", tags=["Admin"], dependencies=[Depends(current_admin)])   # every route here is admin-only

TRANSITIONS = {
    "placed": {"confirmed", "cancelled"},
    "confirmed": {"preparing", "cancelled"},
    "preparing": {"out_for_delivery", "cancelled"},
    "out_for_delivery": {"cancelled"},      # "delivered" is ONLY reachable through OTP verification
}


# ---------- Uploads ----------
@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    ext = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}.get(file.content_type)
    if not ext:
        raise HTTPException(400, "Only JPG, PNG or WEBP images are allowed")
    data = await file.read()
    if len(data) > 2 * 1024 * 1024:
        raise HTTPException(413, "Image must be smaller than 2 MB")
    magic_ok = data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n" or (data[:4] == b"RIFF" and data[8:12] == b"WEBP")
    if not magic_ok:
        raise HTTPException(400, "File is not a valid image")
    name = f"{uuid.uuid4().hex}{ext}"
    (settings.UPLOAD_DIR / name).write_bytes(data)
    return {"url": f"/uploads/{name}"}


# ---------- Products ----------
def _check_refs(db, d: ProductIn):
    if not db.get(Category, d.category_id):
        raise HTTPException(422, "Unknown category")
    if not db.get(Outlet, d.outlet_id):
        raise HTTPException(422, "Unknown outlet")


@router.get("/products")
def admin_products(q: str | None = None, db: Session = Depends(get_db)):
    stmt = select(Product).options(joinedload(Product.category), joinedload(Product.outlet)).order_by(Product.id.desc())
    if q:
        stmt = stmt.where(Product.name.ilike(f"%{q}%"))
    return [product_out(p) for p in db.scalars(stmt).unique()]


@router.post("/products", status_code=201)
def create_product(d: ProductIn, db: Session = Depends(get_db)):
    _check_refs(db, d)
    p = Product(**d.model_dump()); db.add(p); db.commit(); db.refresh(p)
    return product_out(p)


@router.put("/products/{pid}")
def update_product(pid: int, d: ProductIn, db: Session = Depends(get_db)):
    p = db.get(Product, pid)
    if not p:
        raise HTTPException(404, "Product not found")
    _check_refs(db, d)
    for k, v in d.model_dump().items():
        setattr(p, k, v)
    db.commit(); db.refresh(p)
    return product_out(p)


@router.delete("/products/{pid}")
def delete_product(pid: int, db: Session = Depends(get_db)):
    p = db.get(Product, pid)
    if not p:
        raise HTTPException(404, "Product not found")
    if db.scalar(select(func.count()).select_from(OrderItem).where(OrderItem.product_id == pid)):
        p.is_active = False        # keep order history intact
        db.commit()
        return {"message": "Product has past orders, so it was hidden from the store instead of deleted."}
    db.query(CartItem).filter(CartItem.product_id == pid).delete()
    db.delete(p); db.commit()
    return {"message": "Product deleted"}


# ---------- Outlets ----------
@router.get("/outlets")
def admin_outlets(db: Session = Depends(get_db)):
    return [outlet_out(o, db) for o in db.scalars(select(Outlet).order_by(Outlet.id))]


@router.post("/outlets", status_code=201)
def create_outlet(d: OutletIn, db: Session = Depends(get_db)):
    if db.scalar(select(Outlet.id).where(Outlet.name == d.name)):
        raise HTTPException(409, "An outlet with this name already exists")
    o = Outlet(**d.model_dump()); db.add(o); db.commit()
    return outlet_out(o, db)


@router.put("/outlets/{oid}")
def update_outlet(oid: int, d: OutletIn, db: Session = Depends(get_db)):
    o = db.get(Outlet, oid)
    if not o:
        raise HTTPException(404, "Outlet not found")
    clash = db.scalar(select(Outlet.id).where(Outlet.name == d.name, Outlet.id != oid))
    if clash:
        raise HTTPException(409, "An outlet with this name already exists")
    for k, v in d.model_dump().items():
        setattr(o, k, v)
    db.commit()
    return outlet_out(o, db)


@router.delete("/outlets/{oid}")
def delete_outlet(oid: int, db: Session = Depends(get_db)):
    o = db.get(Outlet, oid)
    if not o:
        raise HTTPException(404, "Outlet not found")
    used = db.scalar(select(func.count()).select_from(Order).where(Order.outlet_id == oid)) or db.scalar(
        select(func.count()).select_from(Product).where(Product.outlet_id == oid))
    if used:
        o.is_active = False
        db.commit()
        return {"message": "Outlet has products or orders, so it was set to unavailable instead of deleted."}
    db.delete(o); db.commit()
    return {"message": "Outlet deleted"}


# ---------- Customers ----------
def _cust(u: User, db: Session):
    n = db.scalar(select(func.count()).select_from(Order).where(Order.user_id == u.id))
    spent = db.scalar(select(func.coalesce(func.sum(Order.total), 0)).where(Order.user_id == u.id, Order.status == "delivered"))
    return {"id": u.id, "name": u.name, "email": u.email, "phone": u.phone, "is_active": u.is_active,
            "joined": u.created_at.isoformat() + "Z", "orders": n, "spent": round(spent, 2)}


@router.get("/customers")
def customers(q: str | None = None, db: Session = Depends(get_db)):
    stmt = select(User).where(User.role == "customer").order_by(User.id.desc())
    if q:
        stmt = stmt.where(or_(User.name.ilike(f"%{q}%"), User.email.ilike(f"%{q}%"), User.phone.ilike(f"%{q}%")))
    return [_cust(u, db) for u in db.scalars(stmt)]


@router.get("/customers/{uid}")
def customer_detail(uid: int, db: Session = Depends(get_db)):
    u = db.get(User, uid)
    if not u or u.role != "customer":
        raise HTTPException(404, "Customer not found")
    orders = db.scalars(select(Order).where(Order.user_id == uid).order_by(Order.id.desc())).all()
    return {**_cust(u, db), "order_history": [order_out(o, db, for_customer=False) for o in orders]}


@router.patch("/customers/{uid}/active")
def toggle_customer(uid: int, db: Session = Depends(get_db)):
    u = db.get(User, uid)
    if not u or u.role != "customer":
        raise HTTPException(404, "Customer not found")
    u.is_active = not u.is_active
    db.commit()
    return _cust(u, db)


# ---------- Orders ----------
def _admin_order(o: Order, db: Session):
    d = order_out(o, db, for_customer=False)
    d["customer"] = {"id": o.user.id, "name": o.user.name, "email": o.user.email, "phone": o.user.phone}
    d["otp_verified"] = bool(o.otp and o.otp.verified)
    return d


@router.get("/orders")
def admin_orders(q: str | None = None, status: str | None = None, db: Session = Depends(get_db)):
    stmt = select(Order).options(joinedload(Order.user), joinedload(Order.outlet)).order_by(Order.id.desc()).limit(300)
    if status:
        stmt = stmt.where(Order.status == status)
    if q:
        stmt = stmt.join(User, Order.user_id == User.id).where(or_(Order.order_number.ilike(f"%{q}%"), User.name.ilike(f"%{q}%"), Order.phone.ilike(f"%{q}%")))
    return [_admin_order(o, db) for o in db.scalars(stmt).unique()]


@router.get("/orders/{oid}")
def admin_order(oid: int, db: Session = Depends(get_db)):
    o = db.get(Order, oid)
    if not o:
        raise HTTPException(404, "Order not found")
    return _admin_order(o, db)


@router.patch("/orders/{oid}/status")
def update_status(oid: int, d: StatusIn, db: Session = Depends(get_db)):
    o = db.get(Order, oid)
    if not o:
        raise HTTPException(404, "Order not found")
    if d.status not in TRANSITIONS.get(o.status, set()):
        raise HTTPException(409, f"Cannot change an order from '{o.status}' to '{d.status}'. Delivered status is set only by OTP verification.")
    if d.status == "cancelled":
        restore_stock(db, o)
    if d.status == "out_for_delivery" and o.otp:
        issue_otp(o, OTP_TTL_AFTER_DISPATCH)       # fresh OTP + fresh expiry when the order is dispatched
    o.status = d.status
    db.commit()
    return _admin_order(o, db)
