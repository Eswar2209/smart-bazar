import { Link } from 'react-router-dom';
import SafeImg from './SafeImg';

export const Stars = ({ v }) => <span className="stars" aria-label={`${v} out of 5`}>{'\u2605'.repeat(Math.round(v))}{'\u2606'.repeat(5 - Math.round(v))}</span>;

const t12 = (t) => { const [h, m] = t.split(':').map(Number); return `${((h + 11) % 12) + 1}:${String(m).padStart(2, '0')} ${h >= 12 ? 'PM' : 'AM'}`; };
export const hours = (o) => `${t12(o.opens_at)} - ${t12(o.closes_at)}`;

export default function OutletCard({ o }) {
  return (
    <div className="card outlet">
      <SafeImg src={o.image} alt={o.name} />
      <div className="pad stack">
        <div className="row between"><h3 style={{ margin: 0 }}>{o.name}</h3><span className={`tag ${o.is_open ? '' : 'red'}`}>{o.is_open ? 'Open' : 'Closed'}</span></div>
        <div className="muted small">{o.address}, {o.city}</div>
        <div><Stars v={o.rating} /> <b>{o.rating}</b> <span className="muted small">({o.review_count} reviews)</span></div>
        <div className="small">Hours: {hours(o)}<br />Delivery in about {o.delivery_minutes} min &middot; {o.product_count} products available</div>
        <Link to={`/outlets/${o.id}`} className="btn block">Visit Store</Link>
      </div>
    </div>
  );
}
