import { useEffect, useState } from 'react';
import { api, money } from '../../api';

const Bars = ({ rows, label, value, fmt = (v) => v }) => {
  const max = Math.max(1, ...rows.map((r) => r[value]));
  return <div>{rows.length === 0 && <p className="muted">No data yet.</p>}{rows.map((r) => (
    <div key={r[label]} className="row" style={{ marginBottom: 6 }}><span className="small" style={{ width: 150, flexShrink: 0 }}>{r[label]}</span><div className="grow"><div className="bar" style={{ width: `${(r[value] / max) * 100}%` }} /></div><b className="small" style={{ width: 80, textAlign: 'right' }}>{fmt(r[value])}</b></div>))}</div>;
};

export default function Reports() {
  const [r, setR] = useState(null);
  useEffect(() => { api.get('/admin/reports').then((x) => setR(x.data)); }, []);
  if (!r) return <div className="empty">Loading...</div>;
  return (
    <>
      <h1>Sales reports</h1>
      <div className="stats"><div className="stat o"><span className="muted small">Total sales (excl. cancelled)</span><b>{money(r.total_sales)}</b></div></div>
      <div className="grid2" style={{ alignItems: 'start' }}>
        <div className="card pad"><h3>Daily orders (last 14 days)</h3><Bars rows={r.daily_orders.map((d) => ({ ...d, date: d.date.slice(5) }))} label="date" value="orders" /></div>
        <div className="card pad"><h3>Monthly revenue (delivered orders)</h3><Bars rows={r.monthly_revenue} label="month" value="revenue" fmt={money} /></div>
        <div className="card pad" style={{ marginTop: 14 }}><h3>Best-selling products</h3><Bars rows={r.best_sellers} label="name" value="quantity" fmt={(v) => `${v} sold`} /></div>
        <div className="card pad" style={{ marginTop: 14 }}><h3>Most active outlets</h3><Bars rows={r.active_outlets} label="name" value="orders" fmt={(v) => `${v} orders`} /></div>
      </div>
    </>
  );
}
