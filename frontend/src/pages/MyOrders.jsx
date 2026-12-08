import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, errMsg, STATUS } from '../api';
import OrderCard from '../components/OrderCard';

export default function MyOrders() {
  const [orders, setOrders] = useState(null);
  const [err, setErr] = useState('');
  const [filter, setFilter] = useState('');
  useEffect(() => { api.get('/orders').then((r) => setOrders(r.data)).catch((e) => setErr(errMsg(e))); }, []);
  const shown = (orders || []).filter((o) => !filter || o.status === filter);
  return (
    <div className="container">
      <div className="page-title row between wrap"><h1>My orders</h1>
        <select style={{ maxWidth: 200 }} value={filter} onChange={(e) => setFilter(e.target.value)} aria-label="Filter by status"><option value="">All orders</option>{Object.entries(STATUS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></div>
      {err && <div className="alert err">{err}</div>}
      {!orders ? <div className="empty">Loading orders...</div> : shown.length === 0 ? <div className="empty"><h3>No orders yet</h3><Link to="/shop" className="btn">Start shopping</Link></div> : shown.map((o) => <OrderCard key={o.id} o={o} />)}
    </div>
  );
}
