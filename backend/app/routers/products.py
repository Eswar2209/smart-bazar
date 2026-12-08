import math
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session, joinedload
from ..database import get_db
from ..models import Product, Category
from ..services import product_out

router = APIRouter(prefix="/api", tags=["Products & Categories"])


@router.get("/categories")
def categories(db: Session = Depends(get_db)):
    counts = dict(db.execute(select(Product.category_id, func.count()).where(Product.is_active).group_by(Product.category_id)).all())
    return [{"id": c.id, "name": c.name, "slug": c.slug, "image": c.image, "product_count": counts.get(c.id, 0)}
            for c in db.scalars(select(Category).order_by(Category.id))]


@router.get("/products")
def list_products(q: str | None = None, category: str | None = None, outlet_id: int | None = None,
                  min_price: float | None = Query(None, ge=0), max_price: float | None = Query(None, ge=0),
                  offers: bool = False, in_stock: bool = False,
                  sort: str = Query("recommended", pattern="^(recommended|price_asc|price_desc|name|popular|newest)$"),
                  page: int = Query(1, ge=1), limit: int = Query(12, ge=1, le=60), db: Session = Depends(get_db)):
    final = func.coalesce(Product.discount_price, Product.price)
    stmt = select(Product).where(Product.is_active)
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where(or_(Product.name.ilike(like), Product.description.ilike(like)))
    if category:
        stmt = stmt.join(Category, Product.category_id == Category.id).where(Category.slug == category)
    if outlet_id:
        stmt = stmt.where(Product.outlet_id == outlet_id)
    if min_price is not None:
        stmt = stmt.where(final >= min_price)
    if max_price is not None:
        stmt = stmt.where(final <= max_price)
    if offers:
        stmt = stmt.where(Product.discount_price.is_not(None))
    if in_stock:
        stmt = stmt.where(Product.stock > 0)
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    order = {"price_asc": final.asc(), "price_desc": final.desc(), "name": Product.name.asc(),
             "popular": Product.sold_count.desc(), "newest": Product.id.desc(), "recommended": Product.id.asc()}[sort]
    rows = db.scalars(stmt.options(joinedload(Product.category), joinedload(Product.outlet)).order_by(order, Product.id)
                      .offset((page - 1) * limit).limit(limit)).unique().all()
    return {"items": [product_out(p) for p in rows], "total": total, "page": page, "pages": max(1, math.ceil(total / limit))}


@router.get("/products/{pid}")
def product_detail(pid: int, db: Session = Depends(get_db)):
    p = db.get(Product, pid)
    if not p or not p.is_active:
        raise HTTPException(404, "Product not found")
    return product_out(p)
