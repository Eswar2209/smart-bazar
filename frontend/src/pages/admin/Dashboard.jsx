import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, money, dt, STATUS } from '../../api';
import OTPVerification from '../../components/OTPVerification';

export default function Dashboard() {
  const [s, setS] = useState(null);
  const [recent, setRecent] = useState([]);
  const load = () => { api.get('/admin/stats').then((r) => setS(r.data)); api.get('/admin/orders').then((r) => setRecent(r.data.slice(0, 6))); };
  useEffect(load, []);
  if (!s) return <div className="empty">Loading...</div>;
  const cards = [['Total orders', s.total_orders], ['Pending orders', s.pending_orders, 'o'], ['Delivered orders', s.delivered_orders], ['Total revenue', money(s.total_revenue), 'o'], ['Customers', s.total_customers], ['Products', s.total_products], ['Outlets', s.total_outlets]];
  return (
    <>
      <h1>Dashboard</h1>
      <div className="stats">{cards.map(([l, v, c]) => <div key={l} className={`stat ${c || ''}`}><span className="muted small">{l}</span><b>{v}</b></div>)}</div>
      <div className="grid2" style={{ alignItems: 'start' }}>
        <div><div className="row between"><h3>Recent orders</h3><Link to="/admin/orders" className="small" style={{ color: 'var(--green)' }}>View all</Link></div>
          <div className="table-wrap"><table><thead><tr><th>Order</th><th>Customer</th><th>Total</th><th>Status</th></tr></thead><tbody>
            {recent.map((o) => <tr key={o.id}><td>{o.order_number}<div className="muted small">{dt(o.created_at)}</div></td><td>{o.customer.name}</td><td>{money(o.total)}</td><td>{STATUS[o.status]}</td></tr>)}
            {recent.length === 0 && <tr><td colSpan={4} className="muted">No orders yet.</td></tr>}</tbody></table></div></div>
        <OTPVerification mode="verify" onChange={load} />
      </div>
    </>
  );
}
