import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import ProductCard from '../components/ProductCard';
import CategoryCard from '../components/CategoryCard';
import OutletCard from '../components/OutletCard';
import SafeImg from '../components/SafeImg';

const Section = ({ title, to, children }) => (
  <section className="section"><div className="section-head"><h2>{title}</h2>{to && <Link to={to} className="small" style={{ color: 'var(--green)', fontWeight: 600 }}>View all</Link>}</div>{children}</section>
);

export default function Home() {
  const [d, setD] = useState({ cats: [], popular: [], best: [], offers: [], outlets: [] });
  const [err, setErr] = useState('');
  useEffect(() => {
    Promise.all([api.get('/categories'), api.get('/products?limit=8'), api.get('/products?sort=popular&limit=4'), api.get('/products?offers=true&in_stock=true&limit=4&sort=price_asc'), api.get('/outlets')])
      .then(([c, p, b, o, ou]) => setD({ cats: c.data, popular: p.data.items, best: b.data.items, offers: o.data.items, outlets: ou.data.slice(0, 3) }))
      .catch(() => setErr('Could not load the store. Please make sure the backend is running on port 8000.'));
  }, []);
  return (
    <>
      <div className="hero"><div className="container">
        <div className="stack">
          <span className="promo">Free delivery above {'\u20B9'}499</span>
          <h1>Fresh groceries from your local outlets, at your door.</h1>
          <p>Fruits, vegetables, dairy, staples and household needs from trusted neighbourhood stores. Pay when it arrives.</p>
          <div className="row"><Link to="/shop" className="btn orange">Shop now</Link><Link to="/outlets" className="btn ghost">Browse outlets</Link></div>
        </div>
        <SafeImg src="https://loremflickr.com/800/500/grocery,vegetables?lock=7" alt="Fresh groceries" />
      </div></div>
      <div className="container">
        {err && <div className="alert err" style={{ marginTop: 16 }}>{err}</div>}
        <Section title="Shop by Category"><div className="grid g-cat">{d.cats.map((c) => <CategoryCard key={c.id} c={c} />)}</div></Section>
        <Section title="Popular Products" to="/shop"><div className="grid g-prod">{d.popular.map((p) => <ProductCard key={p.id} p={p} />)}</div></Section>
        <Section title="Best Sellers" to="/shop?sort=popular"><div className="grid g-prod">{d.best.map((p) => <ProductCard key={p.id} p={p} />)}</div></Section>
        <Section title="Special Offers" to="/shop?offers=true"><div className="grid g-prod">{d.offers.map((p) => <ProductCard key={p.id} p={p} />)}</div></Section>
        <Section title="Featured Grocery Outlets" to="/outlets"><div className="grid g-out">{d.outlets.map((o) => <OutletCard key={o.id} o={o} />)}</div></Section>
      </div>
    </>
  );
}
