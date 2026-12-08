import hmac, hashlib, secrets
from datetime import datetime, timedelta
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from .config import settings
from .models import Product, Outlet, DeliveryOTP, Order, Review

FREE_DELIVERY_ABOVE = 499.0
DELIVERY_FEE = 40.0
OTP_TTL_AFTER_DISPATCH = timedelta(hours=12)
OTP_TTL_INITIAL = timedelta(days=3)


def ist_now() -> datetime:
    return datetime.utcnow() + timedelta(hours=5, minutes=30)


def eff_price(p: Product) -> float:
    return p.discount_price if p.discount_price is not None else p.price


def product_out(p: Product) -> dict:
    return {
        "id": p.id, "name": p.name, "description": p.description, "price": p.price,
        "discount_price": p.discount_price, "final_price": eff_price(p), "image": p.image, "unit": p.unit,
        "stock": p.stock, "in_stock": p.stock > 0 and p.is_active, "is_active": p.is_active, "sold_count": p.sold_count,
        "category_id": p.category_id, "category_name": p.category.name, "category_slug": p.category.slug,
        "outlet_id": p.outlet_id, "outlet_name": p.outlet.name,
    }


def outlet_is_open(o: Outlet) -> bool:
    if not o.is_active:
        return False
    t = ist_now().strftime("%H:%M")
    return o.opens_at <= t < o.closes_at


def outlet_out(o: Outlet, db: Session) -> dict:
    count = db.scalar(select(func.count()).select_from(Product).where(Product.outlet_id == o.id, Product.is_active, Product.stock > 0))
    return {
        "id": o.id, "name": o.name, "description": o.description, "address": o.address, "city": o.city, "phone": o.phone,
        "image": o.image, "rating": round(o.rating, 1), "review_count": o.review_count, "opens_at": o.opens_at,
        "closes_at": o.closes_at, "delivery_minutes": o.delivery_minutes, "is_active": o.is_active,
        "is_open": outlet_is_open(o), "product_count": count or 0,
    }


def totals(lines: list[tuple[float, float, int]]) -> dict:
    """lines = (mrp, final_price, qty)"""
    subtotal = sum(m * q for m, _, q in lines)
    discount = sum((m - f) * q for m, f, q in lines)
    after = subtotal - discount
    fee = 0.0 if (not lines or after >= FREE_DELIVERY_ABOVE) else DELIVERY_FEE
    return {"subtotal": round(subtotal, 2), "discount": round(discount, 2), "delivery_fee": fee, "total": round(after + fee, 2),
            "free_delivery_above": FREE_DELIVERY_ABOVE}


def cart_out(cart) -> dict:
    items = []
    for i in cart.items:
        p = i.product
        items.append({"id": i.id, "product_id": p.id, "name": p.name, "image": p.image, "unit": p.unit, "mrp": p.price,
                      "price": eff_price(p), "quantity": i.quantity, "stock": p.stock,
                      "available": p.is_active and p.stock >= i.quantity, "outlet_id": p.outlet_id})
    outlet = cart.items[0].product.outlet if cart.items else None
    t = totals([(i["mrp"], i["price"], i["quantity"]) for i in items])
    return {"items": items, "count": sum(i["quantity"] for i in items),
            "outlet": {"id": outlet.id, "name": outlet.name} if outlet else None, **t,
            "all_available": all(i["available"] for i in items)}


# ---------------- Delivery OTP (generated server-side only; only a hash is stored) ----------------
def _derive(nonce: str, order_id: int) -> str:
    h = hmac.new(settings.SECRET_KEY.encode(), f"otp:{order_id}:{nonce}".encode(), hashlib.sha256).digest()
    return f"{int.from_bytes(h[:8], 'big') % 1_000_000:06d}"


def _hash(otp: str, order_id: int) -> str:
    return hmac.new(settings.SECRET_KEY.encode(), f"verify:{order_id}:{otp}".encode(), hashlib.sha256).hexdigest()


def issue_otp(order: Order, ttl: timedelta = OTP_TTL_INITIAL) -> DeliveryOTP:
    rec = order.otp or DeliveryOTP(order_id=order.id, max_attempts=5, resend_count=0)
    nonce = secrets.token_hex(16)          # CSPRNG
    rec.nonce = nonce
    rec.otp_hash = _hash(_derive(nonce, order.id), order.id)
    rec.expires_at = datetime.utcnow() + ttl
    rec.attempts = 0
    order.otp = rec
    return rec


def reveal_otp(rec: DeliveryOTP) -> str:
    return _derive(rec.nonce, rec.order_id)


def otp_matches(rec: DeliveryOTP, otp: str) -> bool:
    return hmac.compare_digest(rec.otp_hash, _hash(otp, rec.order_id))


def order_items_out(o: Order):
    return [{"id": i.id, "product_id": i.product_id, "name": i.product_name, "image": i.image, "unit_price": i.unit_price,
             "mrp": i.mrp, "quantity": i.quantity, "line_total": round(i.unit_price * i.quantity, 2)} for i in o.items]


def order_out(o: Order, db: Session, *, for_customer: bool = True) -> dict:
    out = {
        "id": o.id, "order_number": o.order_number, "status": o.status, "payment_method": o.payment_method,
        "subtotal": o.subtotal, "discount": o.discount, "delivery_fee": o.delivery_fee, "total": o.total,
        "full_name": o.full_name, "phone": o.phone, "address": o.address, "city": o.city, "state": o.state, "pincode": o.pincode,
        "created_at": o.created_at.isoformat() + "Z", "delivered_at": o.delivered_at.isoformat() + "Z" if o.delivered_at else None,
        "estimated_delivery": (o.created_at + timedelta(minutes=o.outlet.delivery_minutes + 30)).isoformat() + "Z",
        "outlet": {"id": o.outlet.id, "name": o.outlet.name, "address": o.outlet.address, "phone": o.outlet.phone, "city": o.outlet.city},
        "items": order_items_out(o),
    }
    rec = o.otp
    if for_customer and rec:
        expired = datetime.utcnow() > rec.expires_at
        show = o.status == "out_for_delivery" and not rec.verified and not expired and rec.attempts < rec.max_attempts
        out["delivery"] = {
            "verified": rec.verified, "verified_at": rec.verified_at.isoformat() + "Z" if rec.verified_at else None,
            "otp": reveal_otp(rec) if show else None, "expired": expired and not rec.verified,
            "locked": rec.attempts >= rec.max_attempts and not rec.verified, "expires_at": rec.expires_at.isoformat() + "Z",
            "can_resend": o.status == "out_for_delivery" and not rec.verified and rec.resend_count < 3,
        }
        reviewed = db.scalars(select(Review.target_key).where(Review.order_id == o.id)).all()
        out["reviewed"] = list(reviewed)
    return out
