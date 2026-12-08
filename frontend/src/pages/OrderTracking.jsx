import { useCallback, useEffect, useState } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import { api, errMsg, money, dt, STATUS } from '../api';
import { useApp } from '../context';
import OrderTimeline from '../components/OrderTimeline';
import OTPVerification from '../components/OTPVerification';
import SafeImg from '../components/SafeImg';
import { Stars } from '../components/OutletCard';

function ReviewForm({ order, target, label, onDone }) {
  const { notify } = useApp();
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState('');
  const submit = async (e) => {
    e.preventDefault();
    try { await api.post('/reviews', { order_id: order.id, product_id: target.product_id ?? null, rating, comment }); notify('Thanks for your review'); onDone(); }
    catch (e2) { notify(errMsg(e2), 'err'); }
  };
  return (
    <form onSubmit={submit} className="card pad" style={{ marginBottom: 10 }}>
      <b>{label}</b>
      <div className="row" style={{ margin: '8px 0' }}><select style={{ width: 140 }} value={rating} onChange={(e) => setRating(Number(e.target.value))} aria-label="Rating">{[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{n} star{n > 1 && 's'}</option>)}</select><Stars v={rating} /></div>
      <textarea rows={2} placeholder="Write a review (optional)" value={comment} onChange={(e) => setComment(e.target.value)} maxLength={1000} />
      <button className="btn sm" style={{ marginTop: 8 }}>Submit review</button>
    </form>
  );
}

export default function OrderTracking() {
  const { id } = useParams();
  const { state } = useLocation();
  const { notify } = useApp();
  const [o, setO] = useState(null);
  const [err, setErr] = useState('');
  const load = useCallback(() => api.get(`/orders/${id}/tracking`).then((r) => setO(r.data)).catch((e) => setErr(errMsg(e))), [id]);
  useEffect(() => { load(); const t = setInterval(load, 8000); return () => clearInterval(t); }, [load]);   // poll for admin status updates
  if (err) return <div className="container empty"><h2>{err}</h2><Link to="/orders" className="btn">My orders</Link></div>;
  if (!o) return <div className="container empty">Loading...</div>;
  const cancel = async () => {
    if (!window.confirm('Cancel this order?')) return;
    try { setO((await api.post(`/orders/${o.id}/cancel`)).data); notify('Order cancelled'); load(); } catch (e) { notify(errMsg(e), 'err'); }
  };
  const canCancel = ['placed', 'confirmed'].includes(o.status);
  const reviewed = new Set(o.reviewed || []);
  return (
    <div className="container">
      <div className="page-title"><p className="small muted"><Link to="/orders">My orders</Link> / {o.order_number}</p><h1>Order {o.order_number}</h1></div>
      {state?.placed && <div className="alert ok">Your order has been placed. Pay {money(o.total)} in cash on delivery.</div>}
      <div className="card pad">
        <div className="row between wrap"><div><span className="muted small">Current status</span><h2 style={{ margin: 0 }}>{STATUS[o.status]}</h2></div>
          {o.status !== 'delivered' && o.status !== 'cancelled' && <div className="small right"><span className="muted">Estimated delivery</span><br /><b>by {dt(o.estimated_delivery)}</b></div>}
          {o.delivered_at && <div className="small right"><span className="muted">Delivered on</span><br /><b>{dt(o.delivered_at)}</b></div>}</div>
        <OrderTimeline status={o.status} />
        {o.status !== 'cancelled' && <OTPVerification mode="display" delivery={o.delivery} orderId={o.id} onChange={load} />}
        <p className="small muted" style={{ marginBottom: 0 }}>Status updates automatically. Last checked just now.</p>
      </div>
      <div className="cart-grid" style={{ marginTop: 18 }}>
        <div className="card">
          {o.items.map((i) => <div key={i.id} className="cart-item" style={{ gridTemplateColumns: '60px 1fr auto' }}><SafeImg src={i.image} alt={i.name} style={{ width: 60, height: 60 }} /><div><Link to={`/product/${i.product_id}`}><b>{i.name}</b></Link><div className="muted small">{money(i.unit_price)} x {i.quantity}</div></div><b>{money(i.line_total)}</b></div>)}
          <div className="pad">
            <div className="sum-row"><span>Subtotal</span><span>{money(o.subtotal)}</span></div>
            <div className="sum-row"><span>Discount</span><span>- {money(o.discount)}</span></div>
            <div className="sum-row"><span>Delivery</span><span>{o.delivery_fee ? money(o.delivery_fee) : 'FREE'}</span></div>
            <div className="sum-row total"><span>Total</span><span>{money(o.total)}</span></div>
          </div>
        </div>
        <aside className="stack">
          <div className="card pad"><h3>Delivery address</h3><div className="small">{o.full_name}<br />{o.address}<br />{o.city}, {o.state} - {o.pincode}<br />Phone: {o.phone}</div></div>
          <div className="card pad"><h3>Outlet</h3><div className="small"><b>{o.outlet.name}</b><br />{o.outlet.address}, {o.outlet.city}{o.outlet.phone && <><br />{o.outlet.phone}</>}</div></div>
          <div className="card pad"><h3>Payment</h3><div className="small">{o.payment_method === 'cod' ? 'Cash on Delivery' : o.payment_method}<br />Ordered on {dt(o.created_at)}</div></div>
          {canCancel && <button className="btn danger block" onClick={cancel}>Cancel order</button>}
          {['preparing', 'out_for_delivery'].includes(o.status) && <p className="small muted">This order can no longer be cancelled by you. Contact support for help.</p>}
        </aside>
      </div>
      {o.status === 'delivered' && (
        <section className="section"><div className="section-head"><h2>Rate your order</h2></div>
          {!reviewed.has('outlet') ? <ReviewForm order={o} target={{}} label={`Rate ${o.outlet.name}`} onDone={load} /> : <div className="alert ok">You have reviewed the outlet for this order.</div>}
          {o.items.map((i) => reviewed.has(`p${i.product_id}`) ? <div key={i.id} className="small muted" style={{ marginBottom: 6 }}>Reviewed: {i.name}</div> : <ReviewForm key={i.id} order={o} target={{ product_id: i.product_id }} label={`Rate ${i.name}`} onDone={load} />)}
        </section>
      )}
    </div>
  );
}
