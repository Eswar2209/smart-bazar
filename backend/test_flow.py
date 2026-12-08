"""End-to-end test: register -> order (COD) -> admin workflow -> OTP delivery -> review. Run: python test_flow.py"""
import os, tempfile
tmp = tempfile.mkdtemp()
os.environ.update(DATABASE_URL=f"sqlite:///{tmp}/t.db", ADMIN_PASSWORD="Admin12345", SECRET_KEY="test-secret")
from fastapi.testclient import TestClient
from app.main import app

def ok(r, code=200):
    assert r.status_code == code, f"{r.request.method} {r.request.url.path} -> {r.status_code} {r.text}"
    return r.json()

with TestClient(app) as c:
    H = lambda t: {"Authorization": f"Bearer {t}"}
    # 1-2 register / login
    reg = ok(c.post("/api/auth/register", json={"name": "Asha Patel", "email": "asha@example.com", "phone": "9876543210", "password": "Secret123"}), 201)
    ok(c.post("/api/auth/register", json={"name": "X", "email": "asha@example.com", "phone": "9876543210", "password": "Secret123"}), 422)
    assert c.post("/api/auth/register", json={"name": "Asha", "email": "asha@example.com", "phone": "9876543210", "password": "Secret123"}).status_code == 409
    assert reg["user"]["role"] == "customer"
    tok = ok(c.post("/api/auth/login", json={"email": "asha@example.com", "password": "Secret123"}))["access_token"]
    # separate portals
    assert c.post("/api/auth/admin/login", json={"email": "asha@example.com", "password": "Secret123"}).status_code == 401
    assert c.post("/api/auth/login", json={"email": "admin@smartbazar.local", "password": "Admin12345"}).status_code == 401
    atok = ok(c.post("/api/auth/admin/login", json={"email": "admin@smartbazar.local", "password": "Admin12345"}))["access_token"]
    assert c.get("/api/admin/stats", headers=H(tok)).status_code == 403          # customer blocked from admin
    assert c.get("/api/admin/stats").status_code == 401
    assert c.get("/api/cart", headers=H(atok)).status_code == 403                # admin token is not a customer
    # 3-4 catalogue / outlets
    cats = ok(c.get("/api/categories")); assert len(cats) == 11
    prods = ok(c.get("/api/products?limit=60"))["items"]; assert len(prods) >= 30
    assert ok(c.get("/api/products?q=milk"))["total"] >= 1
    assert all(p["final_price"] <= 100 for p in ok(c.get("/api/products?max_price=100&sort=price_desc"))["items"])
    outs = ok(c.get("/api/outlets")); assert len(outs) == 5
    o1 = next(o for o in outs if o["name"] == "Smart Daily Needs")
    items = ok(c.get(f"/api/products?outlet_id={o1['id']}"))["items"]
    milk = next(p for p in items if p["name"] == "Full Cream Milk"); eggs = next(p for p in items if p["name"] == "Farm Eggs")
    other = next(p for p in prods if p["outlet_id"] != o1["id"])
    oos = next(p for p in prods if p["stock"] == 0)
    # 5 cart
    ok(c.post("/api/cart/items", json={"product_id": milk["id"], "quantity": 2}, headers=H(tok)))
    cart = ok(c.post("/api/cart/items", json={"product_id": eggs["id"], "quantity": 1}, headers=H(tok)))
    assert cart["count"] == 3 and cart["outlet"]["id"] == o1["id"]
    assert c.post("/api/cart/items", json={"product_id": other["id"]}, headers=H(tok)).status_code == 409   # single-outlet cart
    assert c.post("/api/cart/items", json={"product_id": oos["id"]}, headers=H(tok)).status_code == 409     # out of stock
    assert c.post("/api/cart/items", json={"product_id": milk["id"], "quantity": 9999}, headers=H(tok)).status_code == 422
    cart = ok(c.patch(f"/api/cart/items/{cart['items'][0]['id']}", json={"quantity": 3}, headers=H(tok)))
    assert cart["subtotal"] == 33*3 + 84 and cart["delivery_fee"] == 40
    # 6-8 checkout (COD only)
    addr = {"full_name": "Asha Patel", "phone": "9876543210", "line": "12 Green Park Society", "city": "Vadodara", "state": "Gujarat", "pincode": "390007"}
    assert c.post("/api/checkout", json={**addr, "payment_method": "online"}, headers=H(tok)).status_code == 422
    assert c.post("/api/checkout", json={**addr, "pincode": "12"}, headers=H(tok)).status_code == 422
    order = ok(c.post("/api/checkout", json={**addr, "save_address": True}, headers=H(tok)), 201)
    oid, num = order["id"], order["order_number"]
    assert order["status"] == "placed" and order["payment_method"] == "cod" and order["outlet"]["id"] == o1["id"]
    assert order["delivery"]["otp"] is None                                   # OTP hidden until dispatched
    assert ok(c.get("/api/cart", headers=H(tok)))["count"] == 0
    assert ok(c.get(f"/api/products/{milk['id']}"))["stock"] == milk["stock"] - 3     # stock reduced
    # customers only see their own orders
    other_tok = ok(c.post("/api/auth/register", json={"name": "Bob Shah", "email": "bob@example.com", "phone": "9123456780", "password": "Secret123"}), 201)["access_token"]
    assert c.get(f"/api/orders/{oid}", headers=H(other_tok)).status_code == 404
    assert c.post(f"/api/orders/{oid}/cancel", headers=H(other_tok)).status_code == 404
    # 9-14 admin flow
    A = H(atok)
    st = ok(c.get("/api/admin/stats", headers=A)); assert st["total_orders"] == 1 and st["pending_orders"] == 1
    lst = ok(c.get("/api/admin/orders?status=placed", headers=A)); assert lst[0]["order_number"] == num and lst[0]["customer"]["email"] == "asha@example.com"
    # admin / customer cannot jump to delivered
    assert c.patch(f"/api/admin/orders/{oid}/status", json={"status": "delivered"}, headers=A).status_code == 422
    assert c.patch(f"/api/admin/orders/{oid}/status", json={"status": "out_for_delivery"}, headers=A).status_code == 409   # can't skip steps
    assert c.post("/api/admin/delivery/verify", json={"order_number": num, "otp": "123456"}, headers=A).status_code == 409  # not out for delivery
    ok(c.patch(f"/api/admin/orders/{oid}/status", json={"status": "confirmed"}, headers=A))
    ok(c.patch(f"/api/admin/orders/{oid}/status", json={"status": "preparing"}, headers=A))
    assert c.post("/api/admin/delivery/verify", json={"order_number": num, "otp": "123456"}, headers=H(tok)).status_code == 403   # customer can't verify
    assert c.post(f"/api/orders/{oid}/cancel", headers=H(tok)).status_code == 409        # too late to cancel
    ok(c.patch(f"/api/admin/orders/{oid}/status", json={"status": "out_for_delivery"}, headers=A))
    # 15 customer sees OTP
    d = ok(c.get(f"/api/orders/{oid}/tracking", headers=H(tok)))
    otp = d["delivery"]["otp"]; assert otp and len(otp) == 6 and otp.isdigit()
    assert [t["current"] for t in d["timeline"]] == [False, False, False, True, False]
    assert "otp" not in str(ok(c.get(f"/api/admin/orders/{oid}", headers=A)).get("delivery", ""))   # admin API never leaks the OTP
    assert c.post(f"/api/reviews", json={"order_id": oid, "rating": 5}, headers=H(tok)).status_code == 409   # not delivered yet
    # 16 OTP verification: wrong OTPs, lockout, resend
    wrong = "000000" if otp != "000000" else "111111"
    for n in range(5):
        r = c.post("/api/admin/delivery/verify", json={"order_number": num, "otp": wrong}, headers=A); assert r.status_code == 400, r.text
    assert c.post("/api/admin/delivery/verify", json={"order_number": num, "otp": otp}, headers=A).status_code == 423    # locked even with right OTP
    assert ok(c.get(f"/api/orders/{oid}", headers=H(tok)))["delivery"]["locked"] is True
    ok(c.post(f"/api/delivery/{oid}/resend", headers=H(tok)))                             # customer requests a fresh OTP
    d = ok(c.get(f"/api/orders/{oid}", headers=H(tok))); new = d["delivery"]["otp"]
    assert c.post("/api/admin/delivery/verify", json={"order_number": num, "otp": "12345"}, headers=A).status_code == 422
    if new != otp:
        assert c.post("/api/admin/delivery/verify", json={"order_number": num, "otp": otp}, headers=A).status_code == 400  # old OTP dead
    res = ok(c.post("/api/admin/delivery/verify", json={"order_number": num.lower(), "otp": new}, headers=A))
    assert res["status"] == "delivered"
    # 17-18 delivered; OTP cannot be reused
    d = ok(c.get(f"/api/orders/{oid}/tracking", headers=H(tok)))
    assert d["status"] == "delivered" and d["delivery"]["verified"] and d["delivery"]["otp"] is None
    assert c.post("/api/admin/delivery/verify", json={"order_number": num, "otp": new}, headers=A).status_code == 409
    assert c.patch(f"/api/admin/orders/{oid}/status", json={"status": "cancelled"}, headers=A).status_code == 409
    # 19 reviews
    assert c.post("/api/reviews", json={"order_id": oid, "rating": 5}, headers=H(other_tok)).status_code == 404
    ok(c.post("/api/reviews", json={"order_id": oid, "rating": 5, "comment": "Fast and fresh"}, headers=H(tok)), 201)
    assert c.post("/api/reviews", json={"order_id": oid, "rating": 4}, headers=H(tok)).status_code == 409   # duplicate
    ok(c.post("/api/reviews", json={"order_id": oid, "product_id": milk["id"], "rating": 4, "comment": "Good milk"}, headers=H(tok)), 201)
    assert c.post("/api/reviews", json={"order_id": oid, "product_id": other["id"], "rating": 4}, headers=H(tok)).status_code == 400
    assert ok(c.get(f"/api/products/{milk['id']}/reviews"))["count"] == 1
    assert ok(c.get(f"/api/outlets/{o1['id']}/reviews"))[0]["comment"] == "Fast and fresh"
    # cancellation restores stock
    ok(c.post("/api/cart/items", json={"product_id": eggs["id"], "quantity": 2}, headers=H(other_tok)))
    o2 = ok(c.post("/api/checkout", json=addr, headers=H(other_tok)), 201)
    before = ok(c.get(f"/api/products/{eggs['id']}"))["stock"]
    ok(c.post(f"/api/orders/{o2['id']}/cancel", headers=H(other_tok)))
    assert ok(c.get(f"/api/products/{eggs['id']}"))["stock"] == before + 2
    assert c.post(f"/api/delivery/{o2['id']}/resend", headers=H(other_tok)).status_code == 409
    # admin management
    p = ok(c.post("/api/admin/products", json={"name": "Test Item", "price": 50, "discount_price": 40, "stock": 5, "category_id": 1, "outlet_id": o1["id"]}, headers=A), 201)
    assert c.post("/api/admin/products", json={"name": "Bad", "price": 50, "discount_price": 60, "stock": 5, "category_id": 1, "outlet_id": 1}, headers=A).status_code == 422
    ok(c.put(f"/api/admin/products/{p['id']}", json={"name": "Test Item 2", "price": 55, "stock": 9, "category_id": 1, "outlet_id": o1["id"]}, headers=A))
    ok(c.delete(f"/api/admin/products/{p['id']}", headers=A))
    ok(c.delete(f"/api/admin/products/{milk['id']}", headers=A))   # has orders -> hidden, not deleted
    assert c.get(f"/api/products/{milk['id']}").status_code == 404
    ot = ok(c.post("/api/admin/outlets", json={"name": "New Outlet", "address": "1 Test Road", "city": "Vadodara"}, headers=A), 201)
    ok(c.delete(f"/api/admin/outlets/{ot['id']}", headers=A))
    assert len(ok(c.get("/api/admin/customers", headers=A))) == 2
    assert ok(c.get(f"/api/admin/customers/{reg['user']['id']}", headers=A))["order_history"][0]["order_number"] == num
    rep = ok(c.get("/api/admin/reports", headers=A)); assert rep["best_sellers"] and rep["active_outlets"][0]["orders"] >= 1 and len(rep["daily_orders"]) == 14
    st = ok(c.get("/api/admin/stats", headers=A)); assert st["delivered_orders"] == 1 and st["total_revenue"] == order["total"]
    # profile + addresses + password reset
    assert len(ok(c.get("/api/customers/me/addresses", headers=H(tok)))) == 1
    ok(c.put("/api/customers/me", json={"name": "Asha P", "phone": "9876543211"}, headers=H(tok)))
    from app.security import create_token
    ok(c.post("/api/auth/reset-password", json={"token": create_token(reg["user"]["id"], "reset", 15), "password": "NewPass123"}))
    ok(c.post("/api/auth/login", json={"email": "asha@example.com", "password": "NewPass123"}))
    assert c.post("/api/auth/reset-password", json={"token": tok, "password": "NewPass123"}).status_code == 400   # access token can't reset
    print("ALL BACKEND TESTS PASSED")
