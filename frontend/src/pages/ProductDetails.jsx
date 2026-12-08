import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { api, money, dt } from '../api';
import { useApp } from '../context';
import SafeImg from '../components/SafeImg';
import { Stars } from '../components/OutletCard';

export default function ProductDetails() {
  const { id } = useParams();
  const { addToCart } = useApp();
  const nav = useNavigate();
  const [p, setP] = useState(null);
  const [rev, setRev] = useState({ reviews: [], average: null, count: 0 });
  const [qty, setQty] = useState(1);
  const [missing, setMissing] = useState(false);
  useEffect(() => {
    setP(null); setMissing(false); setQty(1);
    api.get(`/products/${id}`).then((r) => setP(r.data)).catch(() => setMissing(true));
    api.get(`/products/${id}/reviews`).then((r) => setRev(r.data)).catch(() => {});
  }, [id]);
  if (missing) return <div className="container empty"><h2>Product not found</h2><Link to="/shop" className="btn">Back to shop</Link></div>;
  if (!p) return <div className="container empty">Loading...</div>;
  const add = async () => { if ((await addToCart(p.id, qty)) === 'login') nav('/login'); };
  return (
    <div className="container">
      <p className="muted small" style={{ paddingTop: 14 }}><Link to="/shop">Shop</Link> / <Link to={`/shop?category=${p.category_slug}`}>{p.category_name}</Link> / {p.name}</p>
      <div className="detail">
        <SafeImg src={p.image} alt={p.name} />
        <div className="stack">
          <h1>{p.name}</h1>
          <div className="muted">{p.unit} &middot; Sold by <Link to={`/outlets/${p.outlet_id}`} style={{ color: 'var(--green)', fontWeight: 600 }}>{p.outlet_name}</Link></div>
          {rev.average && <div><Stars v={rev.average} /> {rev.average} <span className="muted small">({rev.count} reviews)</span></div>}
          <div><span className="price" style={{ fontSize: '1.8rem' }}>{money(p.final_price)}</span>{p.discount_price && <><span className="mrp">{money(p.price)}</span> <span className="tag orange">Save {money(p.price - p.discount_price)}</span></>}</div>
          <p>{p.description}</p>
          <div><span className="tag grey">{p.category_name}</span> {p.in_stock ? <span className="tag">{p.stock > 10 ? 'In stock' : `Only ${p.stock} left`}</span> : <span className="tag red">Out of stock</span>}</div>
          {p.in_stock && <div className="row"><div className="qty"><button onClick={() => setQty(Math.max(1, qty - 1))}>-</button><span>{qty}</span><button onClick={() => setQty(Math.min(p.stock, qty + 1))}>+</button></div><button className="btn orange" onClick={add}>Add to cart</button></div>}
        </div>
      </div>
      <section className="section"><div className="section-head"><h2>Customer reviews</h2></div>
        {rev.reviews.length === 0 ? <p className="muted">No reviews yet. Only customers who have received this product can review it.</p> :
          rev.reviews.map((r) => <div key={r.id} className="card pad" style={{ marginBottom: 8 }}><Stars v={r.rating} /> <b>{r.user_name}</b> <span className="muted small">{dt(r.created_at)}</span><div>{r.comment}</div></div>)}
      </section>
    </div>
  );
}
