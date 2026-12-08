import { useEffect, useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { api } from '../api';
import { useApp } from '../context';

export default function Navbar() {
  const { user, logoutCustomer, cart, city, setCity } = useApp();
  const [q, setQ] = useState('');
  const [cities, setCities] = useState([]);
  const nav = useNavigate();
  useEffect(() => { api.get('/outlets/cities').then((r) => setCities(r.data)).catch(() => {}); }, []);
  const submit = (e) => { e.preventDefault(); nav(`/shop?q=${encodeURIComponent(q)}`); };
  return (
    <>
      <div className="topbar"><div className="container row between"><span>Free delivery on orders above {'\u20B9'}499</span><span>Cash on Delivery available</span></div></div>
      <header className="header">
        <div className="container row">
          <Link to="/" className="logo">Smart<span>Bazar</span></Link>
          <div className="loc">
            <select aria-label="Delivery location" value={city} onChange={(e) => { setCity(e.target.value); nav(e.target.value ? `/outlets?city=${encodeURIComponent(e.target.value)}` : '/outlets'); }}>
              <option value="">All locations</option>
              {cities.map((c) => <option key={c}>{c}</option>)}
            </select>
          </div>
          <form className="search" onSubmit={submit}>
            <input placeholder="Search for groceries, brands and more" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search products" />
            <button className="btn" type="submit">Search</button>
          </form>
          <div className="grow" />
          {user ? (
            <div className="row"><Link to="/profile" className="small"><b>{user.name.split(' ')[0]}</b></Link><button className="btn ghost sm" onClick={logoutCustomer}>Logout</button></div>
          ) : (<div className="row"><Link to="/login" className="btn ghost sm">Login</Link><Link to="/register" className="btn sm">Register</Link></div>)}
          <Link to="/cart" className="cart-link">Cart<span className="badge">{cart.count || 0}</span></Link>
        </div>
      </header>
      <nav className="nav"><div className="container">
        <NavLink to="/" end>Home</NavLink><NavLink to="/shop">Shop</NavLink><NavLink to="/outlets">Outlets</NavLink>
        {user && <NavLink to="/orders">My Orders</NavLink>}{user && <NavLink to="/profile">Profile</NavLink>}
      </div></nav>
    </>
  );
}
