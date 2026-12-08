from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import current_customer
from ..models import Review, Order, Outlet
from ..schemas import ReviewIn

router = APIRouter(prefix="/api", tags=["Reviews"])


def _out(r: Review):
    return {"id": r.id, "rating": r.rating, "comment": r.comment, "user_name": r.user.name.split()[0], "created_at": r.created_at.isoformat() + "Z",
            "product_id": r.product_id}


@router.post("/reviews", status_code=201)
def create_review(data: ReviewIn, user=Depends(current_customer), db: Session = Depends(get_db)):
    o = db.get(Order, data.order_id)
    if not o or o.user_id != user.id:
        raise HTTPException(404, "Order not found")
    if o.status != "delivered":
        raise HTTPException(409, "You can review an order only after it has been delivered")
    if data.product_id is not None and data.product_id not in {i.product_id for i in o.items}:
        raise HTTPException(400, "That product is not part of this order")
    key = "outlet" if data.product_id is None else f"p{data.product_id}"
    if db.scalar(select(Review.id).where(Review.order_id == o.id, Review.target_key == key)):
        raise HTTPException(409, "You have already reviewed this purchase")
    r = Review(user_id=user.id, order_id=o.id, outlet_id=o.outlet_id, product_id=data.product_id, target_key=key,
               rating=data.rating, comment=(data.comment or "").strip() or None)
    db.add(r)
    try:
        db.flush()
        if data.product_id is None:
            outlet = db.get(Outlet, o.outlet_id)
            outlet.rating = round((outlet.rating * outlet.review_count + data.rating) / (outlet.review_count + 1), 2)
            outlet.review_count += 1
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "You have already reviewed this purchase")
    return _out(r)


@router.get("/products/{pid}/reviews")
def product_reviews(pid: int, db: Session = Depends(get_db)):
    rows = db.scalars(select(Review).where(Review.product_id == pid).order_by(Review.id.desc()).limit(50)).all()
    avg = db.scalar(select(func.avg(Review.rating)).where(Review.product_id == pid))
    return {"average": round(avg, 1) if avg else None, "count": len(rows), "reviews": [_out(r) for r in rows]}


@router.get("/outlets/{oid}/reviews")
def outlet_reviews(oid: int, db: Session = Depends(get_db)):
    rows = db.scalars(select(Review).where(Review.outlet_id == oid, Review.product_id.is_(None)).order_by(Review.id.desc()).limit(50)).all()
    return [_out(r) for r in rows]
