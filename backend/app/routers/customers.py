from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import current_customer
from ..models import Address
from ..schemas import ProfileIn, PasswordChangeIn, AddressIn, UserOut
from ..security import hash_password, verify_password

router = APIRouter(prefix="/api/customers", tags=["Customers"])


def _addr(a: Address):
    return {"id": a.id, "full_name": a.full_name, "phone": a.phone, "line": a.line, "city": a.city, "state": a.state,
            "pincode": a.pincode, "is_default": a.is_default}


@router.get("/me", response_model=UserOut)
def me(user=Depends(current_customer)):
    return user


@router.put("/me", response_model=UserOut)
def update_me(data: ProfileIn, user=Depends(current_customer), db: Session = Depends(get_db)):
    user.name, user.phone = data.name.strip(), data.phone
    db.commit()
    return user


@router.post("/me/password")
def change_password(data: PasswordChangeIn, user=Depends(current_customer), db: Session = Depends(get_db)):
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(400, "Current password is incorrect")
    user.password_hash = hash_password(data.new_password)
    db.commit()
    return {"message": "Password changed"}


@router.get("/me/addresses")
def list_addresses(user=Depends(current_customer), db: Session = Depends(get_db)):
    rows = db.scalars(select(Address).where(Address.user_id == user.id).order_by(Address.is_default.desc(), Address.id.desc())).all()
    return [_addr(a) for a in rows]


def _set_default(db, user, addr):
    if addr.is_default:
        for a in db.scalars(select(Address).where(Address.user_id == user.id, Address.id != addr.id)):
            a.is_default = False


@router.post("/me/addresses", status_code=201)
def add_address(data: AddressIn, user=Depends(current_customer), db: Session = Depends(get_db)):
    a = Address(user_id=user.id, **data.model_dump())
    db.add(a); db.flush(); _set_default(db, user, a); db.commit()
    return _addr(a)


def _own(db, user, aid):
    a = db.get(Address, aid)
    if not a or a.user_id != user.id:       # customers can only touch their own data
        raise HTTPException(404, "Address not found")
    return a


@router.put("/me/addresses/{aid}")
def edit_address(aid: int, data: AddressIn, user=Depends(current_customer), db: Session = Depends(get_db)):
    a = _own(db, user, aid)
    for k, v in data.model_dump().items():
        setattr(a, k, v)
    _set_default(db, user, a); db.commit()
    return _addr(a)


@router.delete("/me/addresses/{aid}", status_code=204)
def delete_address(aid: int, user=Depends(current_customer), db: Session = Depends(get_db)):
    db.delete(_own(db, user, aid)); db.commit()
