from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import current_admin
from ..models import Order, OrderItem, User, Product, Outlet

router = APIRouter(prefix="/api/admin", tags=["Reports"], dependencies=[Depends(current_admin)])


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    cnt = lambda stmt: db.scalar(stmt) or 0
    return {
        "total_orders": cnt(select(func.count()).select_from(Order)),
        "total_customers": cnt(select(func.count()).select_from(User).where(User.role == "customer")),
        "total_products": cnt(select(func.count()).select_from(Product).where(Product.is_active)),
        "total_outlets": cnt(select(func.count()).select_from(Outlet)),
        "total_revenue": round(cnt(select(func.coalesce(func.sum(Order.total), 0)).where(Order.status == "delivered")), 2),
        "pending_orders": cnt(select(func.count()).select_from(Order).where(Order.status.in_(["placed", "confirmed", "preparing", "out_for_delivery"]))),
        "delivered_orders": cnt(select(func.count()).select_from(Order).where(Order.status == "delivered")),
    }


@router.get("/reports")
def reports(db: Session = Depends(get_db)):
    now = datetime.utcnow()
    orders = db.scalars(select(Order).where(Order.created_at >= now - timedelta(days=365))).all()
    live = [o for o in orders if o.status != "cancelled"]
    daily = defaultdict(lambda: {"orders": 0, "sales": 0.0})
    monthly = defaultdict(float)
    for o in live:
        d = o.created_at.strftime("%Y-%m-%d")
        daily[d]["orders"] += 1; daily[d]["sales"] += o.total
        if o.status == "delivered":
            monthly[o.created_at.strftime("%Y-%m")] += o.total
    days = [(now - timedelta(days=n)).strftime("%Y-%m-%d") for n in range(13, -1, -1)]
    best = db.execute(select(OrderItem.product_name, func.sum(OrderItem.quantity).label("qty"), func.sum(OrderItem.quantity * OrderItem.unit_price).label("rev"))
                      .join(Order, Order.id == OrderItem.order_id).where(Order.status != "cancelled")
                      .group_by(OrderItem.product_name).order_by(func.sum(OrderItem.quantity).desc()).limit(8)).all()
    active = db.execute(select(Outlet.name, func.count(Order.id).label("orders"), func.coalesce(func.sum(Order.total), 0).label("sales"))
                        .join(Order, Order.outlet_id == Outlet.id).where(Order.status != "cancelled")
                        .group_by(Outlet.name).order_by(func.count(Order.id).desc()).limit(6)).all()
    return {
        "total_sales": round(sum(o.total for o in live), 2),
        "daily_orders": [{"date": d, "orders": daily[d]["orders"], "sales": round(daily[d]["sales"], 2)} for d in days],
        "monthly_revenue": [{"month": m, "revenue": round(v, 2)} for m, v in sorted(monthly.items())],
        "best_sellers": [{"name": r[0], "quantity": int(r[1]), "revenue": round(r[2], 2)} for r in best],
        "active_outlets": [{"name": r[0], "orders": r[1], "sales": round(r[2], 2)} for r in active],
    }
