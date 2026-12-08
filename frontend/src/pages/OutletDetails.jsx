import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api, dt } from '../api';
import ProductCard from '../components/ProductCard';
import SafeImg from '../components/SafeImg';
import { Stars, hours } from '../components/OutletCard';

export default function OutletDetails() {
  const { id } = useParams();
  const [o, setO] = useState(null);
  const [items, setItems] = useState([]);
  const [revs, setRevs] = useState([]);
  const [q, setQ] = useState('');
  const [missing, setMissing] = useState(false);
  useEffect(() => {
    api.get(`/outlets/${id}`).then((r) => setO(r.data)).catch(() => setMissing(true));
    api.get(`/outlets/${id}/reviews`).then((r) => setRevs(r.data)).catch(() => {});
  }, [id]);
  useEffect(() => { api.get('/products', { params: { outlet_id: id, q: q || undefined, limit: 60 } }).then((r) => setItems(r.data.items)); }, [id, q]);
  if (missing) return <div className="container empty"><h2>Outlet not found</h2><Link to="/outlets" className="btn">All outlets</Link></div>;
  if (!o) return <div className="container empty">Loading...</div>;
  return (
    <div className="container">
      <div className="card" style={{ marginTop: 18, display: 'grid', gridTemplateColumns: 'minmax(0,1fr) minmax(0,2fr)' }}>
        <SafeImg src={o.image} alt={o.name} style={{ width: '100%', height: '100%', minHeight: 180, objectFit: 'cover' }} />
        <div className="pad stack">
          <div className="row between"><h1 style={{ margin: 0 }}>{o.name}</h1><span className={`tag ${o.is_open ? '' : 'red'}`}>{o.is_open ? 'Open now' : 'Closed'}</span></div>
          <div><Stars v={o.rating} /> <b>{o.rating}</b> <span className="muted">({o.review_count} reviews)</span></div>
          <div>{o.description}</div>
          <div className="small muted">{o.address}, {o.city}{o.phone && ` \u00B7 ${o.phone}`}<br />Hours: {hours(o)} &middot; Delivery in about {o.delivery_minutes} min &middot; {o.product_count} products available</div>
        </div>
      </div>
      <section className="section"><div className="section-head"><h2>Products at {o.name}</h2><input style={{ maxWidth: 240 }} placeholder="Search in this store" value={q} onChange={(e) => setQ(e.target.value)} /></div>
        {items.length === 0 ? <div className="empty">No products found.</div> : <div className="grid g-prod">{items.map((p) => <ProductCard key={p.id} p={p} />)}</div>}</section>
      <section className="section"><div className="section-head"><h2>Store reviews</h2></div>
        {revs.length === 0 ? <p className="muted">No written reviews yet.</p> : revs.map((r) => <div key={r.id} className="card pad" style={{ marginBottom: 8 }}><Stars v={r.rating} /> <b>{r.user_name}</b> <span className="muted small">{dt(r.created_at)}</span><div>{r.comment}</div></div>)}</section>
    </div>
  );
}
