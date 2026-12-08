from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import current_customer
from ..models import Cart, CartItem, Product
from ..schemas import CartAddIn, CartUpdateIn
from ..services import cart_out

router = APIRouter(prefix="/api/cart", tags=["Cart"])
# Cart policy: a cart holds products from ONE outlet only (every order belongs to exactly one outlet).


def _cart(db, user) -> Cart:
    c = db.scalar(select(Cart).where(Cart.user_id == user.id))
    if not c:
        c = Cart(user_id=user.id); db.add(c); db.flush()
    return c


@router.get("")
def get_cart(user=Depends(current_customer), db: Session = Depends(get_db)):
    c = _cart(db, user); db.commit()
    return cart_out(c)


@router.post("/items")
def add_item(data: CartAddIn, user=Depends(current_customer), db: Session = Depends(get_db)):
    p = db.get(Product, data.product_id)
    if not p or not p.is_active:
        raise HTTPException(404, "Product not found")
    if p.stock <= 0:
        raise HTTPException(409, "This product is out of stock")
    c = _cart(db, user)
    if c.items and c.items[0].product.outlet_id != p.outlet_id:
        if not data.replace:
            raise HTTPException(409, detail={"code": "different_outlet", "message":
                f"Your cart has items from {c.items[0].product.outlet.name}. Clear it to add items from {p.outlet.name}?"})
        for i in list(c.items):
            db.delete(i)
        c.items.clear()
    existing = next((i for i in c.items if i.product_id == p.id), None)
    qty = (existing.quantity if existing else 0) + data.quantity
    if qty > p.stock:
        raise HTTPException(409, f"Only {p.stock} available in stock")
    if existing:
        existing.quantity = qty
    else:
        c.items.append(CartItem(product_id=p.id, quantity=qty))
    db.commit(); db.refresh(c)
    return cart_out(c)


def _item(db, user, iid) -> CartItem:
    i = db.get(CartItem, iid)
    if not i or i.cart.user_id != user.id:
        raise HTTPException(404, "Cart item not found")
    return i


@router.patch("/items/{iid}")
def set_quantity(iid: int, data: CartUpdateIn, user=Depends(current_customer), db: Session = Depends(get_db)):
    i = _item(db, user, iid)
    if data.quantity > i.product.stock:
        raise HTTPException(409, f"Only {i.product.stock} available in stock")
    i.quantity = data.quantity
    db.commit(); db.refresh(i.cart)
    return cart_out(i.cart)


@router.delete("/items/{iid}")
def remove_item(iid: int, user=Depends(current_customer), db: Session = Depends(get_db)):
    i = _item(db, user, iid); c = i.cart
    db.delete(i); db.commit(); db.refresh(c)
    return cart_out(c)


@router.delete("")
def clear_cart(user=Depends(current_customer), db: Session = Depends(get_db)):
    c = _cart(db, user)
    for i in list(c.items):
        db.delete(i)
    db.commit(); db.refresh(c)
    return cart_out(c)
