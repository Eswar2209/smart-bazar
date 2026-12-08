import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useApp } from '../context';
import { money } from '../api';
import SafeImg from './SafeImg';

export default function ProductCard({ p }) {
  const { addToCart } = useApp();
  const nav = useNavigate();
  const [qty, setQty] = useState(1);
  const off = p.discount_price ? Math.round((1 - p.discount_price / p.price) * 100) : 0;
  const add = async () => { if ((await addToCart(p.id, qty)) === 'login') nav('/login'); };
  return (
    <div className="card prod">
      {off > 0 && <span className="off">{off}% OFF</span>}
      <Link to={`/product/${p.id}`}><SafeImg className="pimg" src={p.image} alt={p.name} /></Link>
      <div className="body">
        <Link to={`/product/${p.id}`}><h3>{p.name}</h3></Link>
        <span className="muted small">{p.unit} &middot; <Link to={`/outlets/${p.outlet_id}`}>{p.outlet_name}</Link></span>
        <div><span className="price">{money(p.final_price)}</span>{p.discount_price && <span className="mrp">{money(p.price)}</span>}</div>
        {p.in_stock ? (
          <>
            {p.stock <= 5 && <span className="tag orange" style={{ alignSelf: 'flex-start' }}>Only {p.stock} left</span>}
            <div className="row" style={{ marginTop: 'auto', paddingTop: 6 }}>
              <div className="qty"><button aria-label="Decrease" onClick={() => setQty(Math.max(1, qty - 1))}>-</button><span>{qty}</span><button aria-label="Increase" onClick={() => setQty(Math.min(p.stock, qty + 1))}>+</button></div>
              <button className="btn sm grow" onClick={add}>Add</button>
            </div>
          </>
        ) : (<div style={{ marginTop: 'auto', paddingTop: 6 }}><span className="tag red">Out of stock</span></div>)}
      </div>
    </div>
  );
}
