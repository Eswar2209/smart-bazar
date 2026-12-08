import secrets
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import current_customer
from ..models import Cart, Order, OrderItem, Product, Address
from ..schemas import CheckoutIn
from ..services import eff_price, totals, issue_otp, order_out

router = APIRouter(prefix="/api", tags=["Checkout & Orders"])
CUSTOMER_CANCELLABLE = ("placed", "confirmed")
STEPS = ["placed", "confirmed", "preparing", "out_for_delivery", "delivered"]


def restore_stock(db: Session, order: Order):
    for i in order.items:
        db.execute(update(Product).where(Product.id == i.product_id).values(stock=Product.stock + i.quantity, sold_count=Product.sold_count - i.quantity))


def _own_order(db, user, oid) -> Order:
    o = db.get(Order, oid)
    if not o or o.user_id != user.id:
        raise HTTPException(404, "Order not found")
    return o


@router.post("/checkout", status_code=201)
def checkout(data: CheckoutIn, user=Depends(current_customer), db: Session = Depends(get_db)):
    cart = db.scalar(select(Cart).where(Cart.user_id == user.id))
    if not cart or not cart.items:
        raise HTTPException(400, "Your cart is empty")
    outlets = {i.product.outlet_id for i in cart.items}
    if len(outlets) != 1:
        raise HTTPException(409, "Your cart contains items from more than one outlet")
    outlet = cart.items[0].product.outlet
    if not outlet.is_active:
        raise HTTPException(409, f"{outlet.name} is not accepting orders right now")
    for i in cart.items:
        if not i.product.is_active or i.product.stock < i.quantity:
            raise HTTPException(409, f"{i.product.name}: only {max(i.product.stock, 0)} left in stock. Please update your cart.")
    t = totals([(i.product.price, eff_price(i.product), i.quantity) for i in cart.items])
    order = Order(order_number=f"SB{datetime.utcnow():%y%m%d}{secrets.token_hex(3).upper()}", user_id=user.id, outlet_id=outlet.id,
                  payment_method="cod", subtotal=t["subtotal"], discount=t["discount"], delivery_fee=t["delivery_fee"], total=t["total"],
                  full_name=data.full_name.strip(), phone=data.phone, address=data.line.strip(), city=data.city.strip(),
                  state=data.state.strip(), pincode=data.pincode)
    try:
        for i in cart.items:
            # atomic conditional decrement: two simultaneous orders can never oversell stock
            res = db.execute(update(Product).where(Product.id == i.product_id, Product.stock >= i.quantity)
                             .values(stock=Product.stock - i.quantity, sold_count=Product.sold_count + i.quantity))
            if res.rowcount != 1:
                raise HTTPException(409, f"{i.product.name} just went out of stock. Please review your cart.")
            order.items.append(OrderItem(product_id=i.product_id, product_name=i.product.name, image=i.product.image,
                                         unit_price=eff_price(i.product), mrp=i.product.price, quantity=i.quantity))
        db.add(order); db.flush()
        issue_otp(order)                       # delivery OTP generated on the backend only
        if data.save_address:
            db.add(Address(user_id=user.id, full_name=order.full_name, phone=order.phone, line=order.address, city=order.city,
                           state=order.state, pincode=order.pincode))
        for i in list(cart.items):
            db.delete(i)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return order_out(order, db)


@router.get("/orders")
def my_orders(user=Depends(current_customer), db: Session = Depends(get_db)):
    rows = db.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.id.desc())).all()
    return [order_out(o, db) for o in rows]


@router.get("/orders/{oid}")
def order_detail(oid: int, user=Depends(current_customer), db: Session = Depends(get_db)):
    return order_out(_own_order(db, user, oid), db)


@router.get("/orders/{oid}/tracking")
def order_tracking(oid: int, user=Depends(current_customer), db: Session = Depends(get_db)):
    o = _own_order(db, user, oid)
    out = order_out(o, db)
    cur = STEPS.index(o.status) if o.status in STEPS else -1
    out["timeline"] = [{"key": s, "done": cur >= n, "current": cur == n} for n, s in enumerate(STEPS)]
    return out


@router.post("/orders/{oid}/cancel")
def cancel_order(oid: int, user=Depends(current_customer), db: Session = Depends(get_db)):
    o = _own_order(db, user, oid)
    if o.status not in CUSTOMER_CANCELLABLE:
        raise HTTPException(409, "This order can no longer be cancelled because it is already being prepared or delivered")
    o.status = "cancelled"
    restore_stock(db, o)
    db.commit()
    return order_out(o, db)
