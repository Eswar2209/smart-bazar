import re
from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict

PHONE_RE = re.compile(r"^[6-9]\d{9}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PIN_RE = re.compile(r"^\d{6}$")


def _phone(v: str) -> str:
    v = re.sub(r"[\s\-]", "", v)
    if v.startswith("+91"):
        v = v[3:]
    if not PHONE_RE.match(v):
        raise ValueError("Enter a valid 10-digit mobile number")
    return v


def _email(v: str) -> str:
    v = v.strip().lower()
    if not EMAIL_RE.match(v) or len(v) > 120:
        raise ValueError("Enter a valid email address")
    return v


def _pw(v: str) -> str:
    if not (re.search(r"[A-Za-z]", v) and re.search(r"\d", v)):
        raise ValueError("Password must contain letters and numbers")
    return v


class RegisterIn(BaseModel):          # note: no role field - customers can never self-register as admin
    name: str = Field(min_length=2, max_length=80)
    email: str
    phone: str
    password: str = Field(min_length=8, max_length=72)
    _e = field_validator("email")(_email)
    _p = field_validator("phone")(_phone)
    _w = field_validator("password")(_pw)


class LoginIn(BaseModel):
    email: str
    password: str = Field(max_length=72)
    _e = field_validator("email")(_email)


class ForgotIn(BaseModel):
    email: str
    _e = field_validator("email")(_email)


class ResetIn(BaseModel):
    token: str
    password: str = Field(min_length=8, max_length=72)
    _w = field_validator("password")(_pw)


class ProfileIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str
    _p = field_validator("phone")(_phone)


class PasswordChangeIn(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=72)
    _w = field_validator("new_password")(_pw)


class AddressIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=80)
    phone: str
    line: str = Field(min_length=5, max_length=250)
    city: str = Field(min_length=2, max_length=60)
    state: str = Field(min_length=2, max_length=60)
    pincode: str
    is_default: bool = False
    _p = field_validator("phone")(_phone)

    @field_validator("pincode")
    @classmethod
    def _pin(cls, v):
        if not PIN_RE.match(v):
            raise ValueError("Pincode must be 6 digits")
        return v


class CartAddIn(BaseModel):
    product_id: int
    quantity: int = Field(1, ge=1, le=50)
    replace: bool = False      # true = discard cart from another outlet


class CartUpdateIn(BaseModel):
    quantity: int = Field(ge=1, le=50)


class CheckoutIn(AddressIn):
    payment_method: Literal["cod"] = "cod"     # online payment is not integrated, so only COD is accepted
    save_address: bool = False


class ProductIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: Optional[str] = Field(None, max_length=2000)
    price: float = Field(gt=0, le=100000)
    discount_price: Optional[float] = Field(None, gt=0)
    image: Optional[str] = Field(None, max_length=300)
    unit: str = Field("1 pc", max_length=30)
    stock: int = Field(ge=0, le=100000)
    category_id: int
    outlet_id: int
    is_active: bool = True

    @field_validator("discount_price", mode="before")
    @classmethod
    def _blank(cls, v):
        return None if v in ("", 0) else v

    @model_validator(mode="after")
    def _check_discount(self):
        if self.discount_price is not None and self.discount_price >= self.price:
            raise ValueError("Discount price must be lower than the price")
        return self


class OutletIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    address: str = Field(min_length=5, max_length=250)
    city: str = Field(min_length=2, max_length=60)
    phone: Optional[str] = Field(None, max_length=20)
    image: Optional[str] = Field(None, max_length=300)
    opens_at: str = Field("08:00", pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    closes_at: str = Field("22:00", pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    delivery_minutes: int = Field(30, ge=5, le=240)
    is_active: bool = True


class StatusIn(BaseModel):
    status: Literal["confirmed", "preparing", "out_for_delivery", "cancelled"]


class VerifyOtpIn(BaseModel):
    order_number: str = Field(min_length=3, max_length=24)
    otp: str = Field(pattern=r"^\d{6}$")


class ReviewIn(BaseModel):
    order_id: int
    product_id: Optional[int] = None      # null = review the outlet
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    phone: str
    role: str
