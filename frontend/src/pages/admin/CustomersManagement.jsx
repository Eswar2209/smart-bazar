import { useEffect, useState } from 'react';
import { api, errMsg, money, dt, STATUS } from '../../api';
import { useApp } from '../../context';

export default function CustomersManagement() {
  const { notify } = useApp();
  const [rows, setRows] = useState([]);
  const [q, setQ] = useState('');
  const [sel, setSel] = useState(null);
  const load = () => api.get('/admin/customers', { params: { q: q || undefined } }).then((r) => setRows(r.data));
  useEffect(() => { const t = setTimeout(load, 250); return () => clearTimeout(t); }, [q]); // eslint-disable-line
  const toggle = async (c) => {
    if (c.is_active && !window.confirm(`Disable ${c.name}'s account? They will be unable to log in.`)) return;
    try { await api.patch(`/admin/customers/${c.id}/active`); notify('Account updated'); load(); } catch (e) { notify(errMsg(e), 'err'); }
  };
  const view = async (c) => { try { setSel((await api.get(`/admin/customers/${c.id}`)).data); } catch (e) { notify(errMsg(e), 'err'); } };
  return (
    <>
      <div className="row between wrap"><h1>Customers</h1><input style={{ maxWidth: 260 }} placeholder="Search name, email, phone" value={q} onChange={(e) => setQ(e.target.value)} /></div>
      <div className="table-wrap"><table><thead><tr><th>Customer</th><th>Phone</th><th>Joined</th><th>Orders</th><th>Spent (delivered)</th><th>Account</th><th></th></tr></thead><tbody>
        {rows.map((c) => <tr key={c.id}><td><b>{c.name}</b><div className="muted small">{c.email}</div></td><td>{c.phone}</td><td>{dt(c.joined)}</td><td>{c.orders}</td><td>{money(c.spent)}</td><td>{c.is_active ? <span className="tag">Active</span> : <span className="tag red">Disabled</span>}</td>
          <td><div className="row"><button className="btn ghost sm" onClick={() => view(c)}>Order history</button><button className={`btn sm ${c.is_active ? 'danger' : ''}`} onClick={() => toggle(c)}>{c.is_active ? 'Disable' : 'Enable'}</button></div></td></tr>)}
        {rows.length === 0 && <tr><td colSpan={7} className="muted">No customers found.</td></tr>}
      </tbody></table></div>
      {sel && <div className="modal-bg"><div className="modal" style={{ maxWidth: 760 }}>
        <div className="row between"><h2>{sel.name}</h2><button className="btn ghost sm" onClick={() => setSel(null)}>Close</button></div>
        <p className="muted small">{sel.email} &middot; {sel.phone} &middot; {sel.orders} orders</p>
        {sel.order_history.length === 0 ? <p className="muted">No orders yet.</p> : <table><thead><tr><th>Order</th><th>Date</th><th>Items</th><th>Total</th><th>Status</th></tr></thead><tbody>
          {sel.order_history.map((o) => <tr key={o.id}><td>{o.order_number}</td><td>{dt(o.created_at)}</td><td>{o.items.map((i) => `${i.name} x${i.quantity}`).join(', ')}</td><td>{money(o.total)}</td><td>{STATUS[o.status]}</td></tr>)}</tbody></table>}
      </div></div>}
    </>
  );
}
