import { useEffect, useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { api, money } from "../api.js";
import { useApp } from "../App.jsx";

export default function Cart() {
  const { cart, setCart, refreshCart, notify } = useApp();
  const nav = useNavigate();
  const [addrs, setAddrs] = useState([]);
  const [addr, setAddr] = useState("");
  const [pay, setPay] = useState("");
  const [summary, setSummary] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => { api("/addresses").then((a) => { setAddrs(a); if (a[0]) setAddr(a[0].id); }); }, []);
  useEffect(() => {
    let cancelled = false;
    setSummary(null);
    api("/checkout/summary").then((result) => { if (!cancelled) setSummary(result); })
      .catch((e) => { if (!cancelled) notify(e.message); });
    return () => { cancelled = true; };
  }, [cart.total, cart.count]);
  const qty = async (pid, q) => {
    try { setCart(await api(`/cart/${pid}`, { method: "PUT", body: { qty: q } })); } catch (e) { notify(e.message); }
  };
  const remove = async (pid) => setCart(await api(`/cart/${pid}`, { method: "DELETE" }));

  const place = async () => {
    if (!addr) return notify("Add a delivery address in My Account first");
    if (!pay) return notify("Choose a payment method to continue");
    setBusy(true);
    try {
      const o = await api("/orders", { method: "POST", body: { address_id: Number(addr), payment_method: pay } });
      if (pay !== "COD") await api(`/orders/${o.id}/pay`, { method: "POST" }); // simulated gateway
      await refreshCart(); notify(`Order #${o.id} placed`); nav("/account?tab=orders");
    } catch (e) { notify(e.message); } finally { setBusy(false); }
  };

  if (!cart.items.length) return <div className="center"><h2>Your cart is empty</h2><Link className="btn" to="/">Start shopping</Link></div>;
  const selectedAddress = addrs.find((a) => String(a.id) === String(addr));
  return (
    <div className="two">
      <div className="card">
        <h2>Your Cart</h2>
        {cart.items.map(({ product: p, qty: q, subtotal }) => (
          <div className="line" key={p.id}>
            <span className="cart-image"><img src={p.image} alt={p.name} /></span>
            <div className="grow"><b>{p.name}</b><div className="muted small">{p.unit} · {money(p.price)}</div></div>
            <div className="qty"><button onClick={() => qty(p.id, q - 1)}>−</button><span>{q}</span><button onClick={() => qty(p.id, q + 1)}>+</button></div>
            <b className="w80">{money(subtotal)}</b>
            <button className="x" onClick={() => remove(p.id)}>✕</button>
          </div>))}
      </div>
      <div className="card">
        <h3>Checkout</h3>
        <label>Delivery address</label>
        {addrs.length ? <select value={addr} onChange={(e) => setAddr(e.target.value)}>
          {addrs.map((a) => <option key={a.id} value={a.id}>{a.label}: {a.line1}, {a.city} · {a.phone || "phone needed"}</option>)}</select>
          : <p className="err small">No address saved. <Link to="/account?tab=addresses">Add one</Link></p>}
        {selectedAddress && !selectedAddress.phone && <p className="err small">Add a delivery phone number in <Link to="/account?tab=addresses">My Account → Addresses</Link>.</p>}
        <label>Payment</label>
        <select value={pay} onChange={(e) => setPay(e.target.value)} required>
          <option value="" disabled>Choose a payment method</option>
          <option value="COD">Cash on Delivery</option><option value="UPI">UPI (simulated)</option><option value="CARD">Card (simulated)</option></select>
        {pay === "UPI" && <div className="upi-demo">
          <div className="upi-demo-pattern" aria-hidden="true"><span>DEMO</span></div>
          <div><b>UPI scan preview</b><p className="small muted">Demo only — not a real or scannable payment QR.</p></div>
        </div>}
        <div className="sum"><span>Items</span><span>{money(summary?.subtotal ?? cart.total)}</span></div>
        {summary?.discount_amount > 0 && <div className="sum offer-line"><span>First-order offer · {summary.coupon_code}</span><span>−{money(summary.discount_amount)}</span></div>}
        <div className="sum"><span>Delivery</span><span>{summary ? (summary.delivery_fee ? money(summary.delivery_fee) : "FREE") : "Checking…"}</span></div>
        <div className="sum total"><span>Total</span><span>{summary ? money(summary.total) : "Checking…"}</span></div>
        <p className="small muted">Free delivery above ₹299.</p>
        <button className="btn full" disabled={busy || !pay || !summary || !selectedAddress?.phone} onClick={place}>{busy ? "Placing…" : "Place order"}</button>
      </div>
    </div>
  );
}
