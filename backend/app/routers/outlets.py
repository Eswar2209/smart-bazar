from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Outlet
from ..services import outlet_out

router = APIRouter(prefix="/api/outlets", tags=["Outlets"])


@router.get("")
def list_outlets(q: str | None = None, city: str | None = None, min_rating: float = Query(0, ge=0, le=5),
                 open_now: bool = False, db: Session = Depends(get_db)):
    stmt = select(Outlet).where(Outlet.is_active, Outlet.rating >= min_rating)
    if q:
        stmt = stmt.where(Outlet.name.ilike(f"%{q.strip()}%") | Outlet.address.ilike(f"%{q.strip()}%"))
    if city:
        stmt = stmt.where(Outlet.city == city)
    out = [outlet_out(o, db) for o in db.scalars(stmt.order_by(Outlet.rating.desc()))]
    return [o for o in out if o["is_open"]] if open_now else out


@router.get("/cities")
def cities(db: Session = Depends(get_db)):
    return sorted(set(db.scalars(select(Outlet.city).where(Outlet.is_active))))


@router.get("/{oid}")
def outlet_detail(oid: int, db: Session = Depends(get_db)):
    o = db.get(Outlet, oid)
    if not o or not o.is_active:
        raise HTTPException(404, "Outlet not found")
    return outlet_out(o, db)
