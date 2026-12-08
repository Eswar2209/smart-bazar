import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api, money, errMsg } from '../api';
import { useApp } from '../context';

export default function Checkout() {
  const { user, cart, refreshCart, setCart } = useApp();
  const nav = useNavigate();
  const [f, setF] = useState({ full_name: user.name, phone: user.phone, line: '', city: '', state: '', pincode: '' });
  const [addrs, setAddrs] = useState([]);
  const [save, setSave] = useState(false);
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    refreshCart();
    api.get('/customers/me/addresses').then((r) => { setAddrs(r.data); const d = r.data.find((a) => a.is_default) || r.data[0]; if (d) pick(d); });
  }, []); // eslint-disable-line
  const pick = (a) => setF({ full_name: a.full_name, phone: a.phone, line: a.line, city: a.city, state: a.state, pincode: a.pincode });
  const on = (k) => (e) => setF({ ...f, [k]: e.target.value });
  if (!cart.items.length) return <div className="container empty"><h2>Your cart is empty</h2><Link to="/shop" className="btn">Continue shopping</Link></div>;
  const submit = async (e) => {
    e.preventDefault(); setErr(''); setBusy(true);
    try {
      const { data } = await api.post('/checkout', { ...f, payment_method: 'cod', save_address: save });
      setCart({ items: [], count: 0, subtotal: 0, discount: 0, delivery_fee: 0, total: 0, outlet: null });
      nav(`/orders/${data.id}`, { state: { placed: true } });
    } catch (e2) { setErr(errMsg(e2)); setBusy(false); }
  };
  return (
    <div className="container">
      <div className="page-title"><h1>Checkout</h1></div>
      <form className="checkout-grid" onSubmit={submit}>
        <div className="stack">
          <div className="card pad">
            <h3>Delivery address</h3>
            {addrs.length > 0 && <div className="field"><label>Saved addresses</label><select onChange={(e) => e.target.value && pick(addrs.find((a) => a.id === Number(e.target.value)))} defaultValue=""><option value="">Choose a saved address</option>{addrs.map((a) => <option key={a.id} value={a.id}>{a.line}, {a.city}</option>)}</select></div>}
            <div className="grid2">
              <div className="field"><label>Full name</label><input required minLength={2} value={f.full_name} onChange={on('full_name')} /></div>
              <div className="field"><label>Phone number</label><input required value={f.phone} onChange={on('phone')} inputMode="tel" placeholder="10-digit mobile" /></div>
            </div>
            <div className="field"><label>Delivery address</label><textarea required minLength={5} rows={2} value={f.line} onChange={on('line')} placeholder="House / flat no., street, landmark" /></div>
            <div className="grid2">
              <div className="field"><label>City</label><input required value={f.city} onChange={on('city')} /></div>
              <div className="field"><label>State</label><input required value={f.state} onChange={on('state')} /></div>
              <div className="field"><label>Pincode</label><input required pattern="\d{6}" maxLength={6} value={f.pincode} onChange={on('pincode')} inputMode="numeric" /></div>
            </div>
            <label className="row" style={{ fontWeight: 400 }}><input type="checkbox" checked={save} onChange={(e) => setSave(e.target.checked)} /> Save this address to my profile</label>
          </div>
          <div className="card pad">
            <h3>Payment method</h3>
            <label className="row" style={{ fontWeight: 400 }}><input type="radio" checked readOnly /> <b>Cash on Delivery (COD)</b></label>
            <p className="small muted" style={{ margin: '6px 0 0' }}>Pay in cash when your order arrives. Online payment is not available yet.</p>
          </div>
        </div>
        <aside className="card pad">
          <h3>Order summary</h3>
          <p className="small muted">Outlet: <b>{cart.outlet?.name}</b></p>
          {cart.items.map((i) => <div key={i.id} className="sum-row small"><span>{i.name} x {i.quantity}</span><span>{money(i.price * i.quantity)}</span></div>)}
          <div className="sum-row" style={{ marginTop: 8 }}><span>Subtotal (MRP)</span><span>{money(cart.subtotal)}</span></div>
          <div className="sum-row" style={{ color: 'var(--green-d)' }}><span>Discount</span><span>- {money(cart.discount)}</span></div>
          <div className="sum-row"><span>Delivery</span><span>{cart.delivery_fee ? money(cart.delivery_fee) : 'FREE'}</span></div>
          <div className="sum-row total"><span>Total to pay</span><span>{money(cart.total)}</span></div>
          {err && <div className="alert err" style={{ marginTop: 10 }}>{err}</div>}
          <button className="btn orange block" disabled={busy || !cart.all_available}>{busy ? 'Placing order...' : 'Place order (Cash on Delivery)'}</button>
        </aside>
      </form>
    </div>
  );
}
