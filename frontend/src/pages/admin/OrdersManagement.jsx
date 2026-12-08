import { Fragment, useEffect, useState } from 'react';
import { api, errMsg, money, dt, STATUS } from '../../api';
import { useApp } from '../../context';
import OTPVerification from '../../components/OTPVerification';
import OrderTimeline from '../../components/OrderTimeline';

const NEXT = { placed: ['confirmed'], confirmed: ['preparing'], preparing: ['out_for_delivery'], out_for_delivery: [] };
const LABEL = { confirmed: 'Confirm order', preparing: 'Start preparing', out_for_delivery: 'Mark out for delivery' };

export default function OrdersManagement() {
  const { notify } = useApp();
  const [orders, setOrders] = useState([]);
  const [q, setQ] = useState('');
  const [status, setStatus] = useState('');
  const [open, setOpen] = useState(null);
  const [verifyFor, setVerifyFor] = useState('');
  const load = () => api.get('/admin/orders', { params: { q: q || undefined, status: status || undefined } }).then((r) => setOrders(r.data)).catch((e) => notify(errMsg(e), 'err'));
  useEffect(() => { const t = setTimeout(load, 250); return () => clearTimeout(t); }, [q, status]); // eslint-disable-line
  const setSt = async (o, s) => {
    if (s === 'cancelled' && !window.confirm(`Cancel order ${o.order_number}? Stock will be returned.`)) return;
    try { await api.patch(`/admin/orders/${o.id}/status`, { status: s }); notify(`Order ${o.order_number}: ${STATUS[s]}`); load(); } catch (e) { notify(errMsg(e), 'err'); }
  };
  return (
    <>
      <h1>Orders</h1>
      <div className="row wrap" style={{ marginBottom: 12 }}>
        <input style={{ maxWidth: 300 }} placeholder="Search order ID, customer or phone" value={q} onChange={(e) => setQ(e.target.value)} />
        <select style={{ maxWidth: 200 }} value={status} onChange={(e) => setStatus(e.target.value)}><option value="">All statuses</option>{Object.entries(STATUS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>
        <button className="btn ghost sm" onClick={load}>Refresh</button>
      </div>
      <div style={{ marginBottom: 16 }}><OTPVerification mode="verify" presetOrder={verifyFor} key={verifyFor} onChange={load} /></div>
      <div className="table-wrap"><table>
        <thead><tr><th>Order</th><th>Customer</th><th>Outlet</th><th>Payment</th><th>Total</th><th>Status</th><th>Actions</th></tr></thead>
        <tbody>
          {orders.map((o) => (
            <Fragment key={o.id}>
              <tr>
                <td><b>{o.order_number}</b><div className="muted small">{dt(o.created_at)}</div></td>
                <td>{o.customer.name}<div className="muted small">{o.phone}</div></td><td>{o.outlet.name}</td><td>{o.payment_method === 'cod' ? 'COD' : o.payment_method}</td><td>{money(o.total)}</td>
                <td><span className={`tag ${o.status === 'delivered' ? '' : o.status === 'cancelled' ? 'red' : 'orange'}`}>{STATUS[o.status]}</span></td>
                <td><div className="row wrap">
                  <button className="btn ghost sm" onClick={() => setOpen(open === o.id ? null : o.id)}>{open === o.id ? 'Hide' : 'Details'}</button>
                  {NEXT[o.status]?.map((s) => <button key={s} className="btn sm" onClick={() => setSt(o, s)}>{LABEL[s]}</button>)}
                  {o.status === 'out_for_delivery' && <button className="btn orange sm" onClick={() => { setVerifyFor(o.order_number); window.scrollTo(0, 0); }}>Verify OTP</button>}
                  {['placed', 'confirmed', 'preparing', 'out_for_delivery'].includes(o.status) && <button className="btn danger sm" onClick={() => setSt(o, 'cancelled')}>Cancel</button>}
                </div></td>
              </tr>
              {open === o.id && <tr><td colSpan={7} style={{ background: '#fafbf9' }}>
                <OrderTimeline status={o.status} />
                <div className="grid2"><div className="small"><b>Customer</b><br />{o.customer.name} &middot; {o.customer.email}<br /><b>Deliver to</b><br />{o.full_name}, {o.address}, {o.city}, {o.state} - {o.pincode}<br />Phone {o.phone}</div>
                  <div className="small"><b>Items</b>{o.items.map((i) => <div key={i.id}>{i.name} x {i.quantity} &mdash; {money(i.line_total)}</div>)}<b>Total: {money(o.total)}</b> ({o.payment_method === 'cod' ? 'Cash on Delivery' : o.payment_method})</div></div>
              </td></tr>}
            </Fragment>
          ))}
          {orders.length === 0 && <tr><td colSpan={7} className="muted">No orders found.</td></tr>}
        </tbody></table></div>
    </>
  );
}
