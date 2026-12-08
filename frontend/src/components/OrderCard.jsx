import { Link } from 'react-router-dom';
import { money, dt, STATUS } from '../api';
import SafeImg from './SafeImg';

export default function OrderCard({ o }) {
  const tone = o.status === 'delivered' ? '' : o.status === 'cancelled' ? 'red' : 'orange';
  return (
    <div className="card order-card">
      <div className="head">
        <div><b>{o.order_number}</b><div className="muted small">{dt(o.created_at)}</div></div>
        <div className="small">Outlet<br /><b>{o.outlet.name}</b></div>
        <div className="small">Payment<br /><b>{o.payment_method === 'cod' ? 'Cash on Delivery' : o.payment_method}</b></div>
        <div className="small">Total<br /><b>{money(o.total)}</b></div>
        <span className={`tag ${tone}`} style={{ alignSelf: 'center' }}>{STATUS[o.status]}</span>
      </div>
      <div className="pad stack">
        <div className="mini-items">{o.items.map((i) => <SafeImg key={i.id} src={i.image} alt={i.name} title={i.name} />)}</div>
        <div className="small">{o.items.map((i) => `${i.name} x ${i.quantity}`).join(', ')}</div>
        <div className="muted small">Deliver to: {o.full_name}, {o.address}, {o.city}, {o.state} - {o.pincode}</div>
        <div className="row wrap">
          <Link className="btn sm" to={`/orders/${o.id}`}>View details &amp; track</Link>
          {o.status === 'out_for_delivery' && <span className="tag orange">Your delivery OTP is ready</span>}
        </div>
      </div>
    </div>
  );
}
