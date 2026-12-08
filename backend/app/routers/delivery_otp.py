from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import current_admin, current_customer
from ..models import Order
from ..schemas import VerifyOtpIn
from ..services import issue_otp, otp_matches, OTP_TTL_AFTER_DISPATCH

customer_router = APIRouter(prefix="/api/delivery", tags=["Delivery OTP"])
admin_router = APIRouter(prefix="/api/admin/delivery", tags=["Delivery OTP"])
MAX_RESENDS = 3


@admin_router.post("/verify")
def verify_otp(data: VerifyOtpIn, admin=Depends(current_admin), db: Session = Depends(get_db)):
    o = db.scalar(select(Order).where(Order.order_number == data.order_number.strip().upper()))
    if not o or not o.otp:
        raise HTTPException(404, "Order not found")
    rec = o.otp
    if o.status == "cancelled":
        raise HTTPException(409, "This order was cancelled")
    if o.status == "delivered" or rec.verified:
        raise HTTPException(409, "This order has already been delivered; the OTP cannot be reused")
    if o.status != "out_for_delivery":
        raise HTTPException(409, "Order must be 'Out for Delivery' before the OTP can be verified")
    if datetime.utcnow() > rec.expires_at:
        raise HTTPException(410, "OTP has expired. Ask the customer to request a new OTP.")
    if rec.attempts >= rec.max_attempts:
        raise HTTPException(423, "Too many wrong attempts. Ask the customer to request a new OTP.")
    rec.attempts += 1
    if not otp_matches(rec, data.otp):
        db.commit()
        left = rec.max_attempts - rec.attempts
        raise HTTPException(400, f"Incorrect OTP. {left} attempt(s) left." if left else "Incorrect OTP. Verification is now locked for this order.")
    rec.verified, rec.verified_at, rec.verified_by = True, datetime.utcnow(), admin.id
    o.status, o.delivered_at = "delivered", datetime.utcnow()
    db.commit()
    return {"message": f"OTP verified. Order {o.order_number} marked as Delivered.", "order_number": o.order_number, "status": o.status}


@customer_router.post("/{oid}/resend")
def resend_otp(oid: int, user=Depends(current_customer), db: Session = Depends(get_db)):
    o = db.get(Order, oid)
    if not o or o.user_id != user.id or not o.otp:
        raise HTTPException(404, "Order not found")
    if o.status != "out_for_delivery" or o.otp.verified:
        raise HTTPException(409, "A new OTP can only be requested while the order is out for delivery")
    if o.otp.resend_count >= MAX_RESENDS:
        raise HTTPException(429, "Resend limit reached. Please contact support.")
    rec = issue_otp(o, OTP_TTL_AFTER_DISPATCH)
    rec.resend_count += 1
    db.commit()
    return {"message": "A new OTP has been generated. The previous OTP no longer works."}
