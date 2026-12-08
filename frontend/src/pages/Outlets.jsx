import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { api } from '../api';
import { useApp } from '../context';
import OutletCard from '../components/OutletCard';

export default function Outlets() {
  const [sp, setSp] = useSearchParams();
  const { city } = useApp();
  const [cities, setCities] = useState([]);
  const [list, setList] = useState([]);
  const [loading, setLoading] = useState(true);
  const q = sp.get('q') || '', loc = sp.get('city') ?? city, rating = sp.get('min_rating') || '', open = sp.get('open_now') === 'true';
  const set = (k, v) => { const n = new URLSearchParams(sp); if (v === '' || v === false) n.delete(k); else n.set(k, v); if (k === 'city' && !v) n.set('city', ''); setSp(n); };
  useEffect(() => { api.get('/outlets/cities').then((r) => setCities(r.data)); }, []);
  useEffect(() => {
    setLoading(true);
    api.get('/outlets', { params: { q, city: loc || undefined, min_rating: rating || undefined, open_now: open || undefined } }).then((r) => setList(r.data)).finally(() => setLoading(false));
  }, [q, loc, rating, open]);
  return (
    <div className="container">
      <div className="page-title"><h1>Grocery outlets</h1><span className="muted">Choose an outlet to shop from. One order is delivered from one outlet.</span></div>
      <div className="card pad row wrap" style={{ marginBottom: 16 }}>
        <input style={{ maxWidth: 260 }} placeholder="Search outlets" value={q} onChange={(e) => set('q', e.target.value)} aria-label="Search outlets" />
        <select style={{ maxWidth: 190 }} value={loc} onChange={(e) => set('city', e.target.value)} aria-label="Location"><option value="">All locations</option>{cities.map((c) => <option key={c}>{c}</option>)}</select>
        <select style={{ maxWidth: 170 }} value={rating} onChange={(e) => set('min_rating', e.target.value)} aria-label="Minimum rating"><option value="">Any rating</option><option value="4">4.0 and above</option><option value="4.5">4.5 and above</option></select>
        <label className="row" style={{ fontWeight: 400, margin: 0 }}><input type="checkbox" checked={open} onChange={(e) => set('open_now', e.target.checked)} /> Open now</label>
      </div>
      {loading ? <div className="empty">Loading outlets...</div> : list.length === 0 ? <div className="empty"><h3>No outlets match</h3>Try changing the filters.</div> : <div className="grid g-out">{list.map((o) => <OutletCard key={o.id} o={o} />)}</div>}
    </div>
  );
}
