import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api, errMsg } from '../api';
import { useApp } from '../context';

const blank = { full_name: '', phone: '', line: '', city: '', state: '', pincode: '', is_default: false };

export default function Profile() {
  const { user, setUser, notify, logoutCustomer } = useApp();
  const nav = useNavigate();
  const [p, setP] = useState({ name: user.name, phone: user.phone });
  const [pw, setPw] = useState({ current_password: '', new_password: '' });
  const [addrs, setAddrs] = useState([]);
  const [a, setA] = useState(null);
  const loadA = () => api.get('/customers/me/addresses').then((r) => setAddrs(r.data));
  useEffect(() => { loadA(); }, []);
  const run = async (fn, ok) => { try { await fn(); notify(ok); } catch (e) { notify(errMsg(e), 'err'); } };
  const saveAddr = (e) => { e.preventDefault(); run(async () => { a.id ? await api.put(`/customers/me/addresses/${a.id}`, a) : await api.post('/customers/me/addresses', a); setA(null); loadA(); }, 'Address saved'); };
  const on = (k) => (e) => setA({ ...a, [k]: e.target.value });
  return (
    <div className="container">
      <div className="page-title"><h1>My profile</h1></div>
      <div className="grid2" style={{ alignItems: 'start' }}>
        <div className="stack">
          <form className="card pad" onSubmit={(e) => { e.preventDefault(); run(async () => setUser((await api.put('/customers/me', p)).data), 'Profile updated'); }}>
            <h3>Personal details</h3>
            <div className="field"><label>Name</label><input required minLength={2} value={p.name} onChange={(e) => setP({ ...p, name: e.target.value })} /></div>
            <div className="field"><label>Email</label><input value={user.email} disabled /></div>
            <div className="field"><label>Phone</label><input required value={p.phone} onChange={(e) => setP({ ...p, phone: e.target.value })} /></div>
            <button className="btn">Save changes</button>
          </form>
          <form className="card pad" onSubmit={(e) => { e.preventDefault(); run(async () => { await api.post('/customers/me/password', pw); setPw({ current_password: '', new_password: '' }); }, 'Password changed'); }}>
            <h3>Change password</h3>
            <div className="field"><label>Current password</label><input type="password" required value={pw.current_password} onChange={(e) => setPw({ ...pw, current_password: e.target.value })} /></div>
            <div className="field"><label>New password</label><input type="password" required minLength={8} value={pw.new_password} onChange={(e) => setPw({ ...pw, new_password: e.target.value })} /></div>
            <button className="btn">Update password</button>
          </form>
          <button className="btn danger" onClick={() => { logoutCustomer(); nav('/'); }}>Logout</button>
        </div>
        <div className="card pad">
          <div className="row between"><h3>Delivery addresses</h3>{!a && <button className="btn sm" onClick={() => setA({ ...blank, full_name: user.name, phone: user.phone })}>Add address</button>}</div>
          {a && (
            <form onSubmit={saveAddr} className="card pad" style={{ marginBottom: 12 }}>
              <div className="grid2"><div className="field"><label>Full name</label><input required value={a.full_name} onChange={on('full_name')} /></div><div className="field"><label>Phone</label><input required value={a.phone} onChange={on('phone')} /></div></div>
              <div className="field"><label>Address</label><textarea required rows={2} value={a.line} onChange={on('line')} /></div>
              <div className="grid2"><div className="field"><label>City</label><input required value={a.city} onChange={on('city')} /></div><div className="field"><label>State</label><input required value={a.state} onChange={on('state')} /></div><div className="field"><label>Pincode</label><input required pattern="\d{6}" maxLength={6} value={a.pincode} onChange={on('pincode')} /></div></div>
              <label className="row" style={{ fontWeight: 400 }}><input type="checkbox" checked={a.is_default} onChange={(e) => setA({ ...a, is_default: e.target.checked })} /> Make default</label>
              <div className="row" style={{ marginTop: 10 }}><button className="btn sm">Save</button><button type="button" className="btn ghost sm" onClick={() => setA(null)}>Cancel</button></div>
            </form>
          )}
          {addrs.length === 0 && !a && <p className="muted">No saved addresses yet.</p>}
          {addrs.map((x) => (
            <div key={x.id} className="card pad" style={{ marginBottom: 8 }}>
              <b>{x.full_name}</b> {x.is_default && <span className="tag">Default</span>}<div className="small">{x.line}, {x.city}, {x.state} - {x.pincode}<br />{x.phone}</div>
              <div className="row" style={{ marginTop: 8 }}><button className="btn ghost sm" onClick={() => setA(x)}>Edit</button><button className="btn danger sm" onClick={() => window.confirm('Delete this address?') && run(async () => { await api.delete(`/customers/me/addresses/${x.id}`); loadA(); }, 'Address deleted')}>Delete</button></div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
