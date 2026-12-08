import { useEffect, useState } from 'react';
import { api, errMsg, imgUrl } from '../../api';
import { useApp } from '../../context';
import { hours } from '../../components/OutletCard';

const blank = { name: '', description: '', address: '', city: '', phone: '', image: '', opens_at: '08:00', closes_at: '22:00', delivery_minutes: 30, is_active: true };

export default function OutletsManagement() {
  const { notify } = useApp();
  const [rows, setRows] = useState([]);
  const [f, setF] = useState(null);
  const [err, setErr] = useState('');
  const load = () => api.get('/admin/outlets').then((r) => setRows(r.data));
  useEffect(() => { load(); }, []);
  const on = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const upload = async (e) => {
    const file = e.target.files[0]; if (!file) return;
    const fd = new FormData(); fd.append('file', file);
    try { setF({ ...f, image: (await api.post('/admin/upload', fd)).data.url }); } catch (e2) { setErr(errMsg(e2)); }
  };
  const save = async (e) => {
    e.preventDefault(); setErr('');
    const body = { ...f, delivery_minutes: Number(f.delivery_minutes), image: f.image || null, phone: f.phone || null };
    try { f.id ? await api.put(`/admin/outlets/${f.id}`, body) : await api.post('/admin/outlets', body); notify('Outlet saved'); setF(null); load(); } catch (e2) { setErr(errMsg(e2)); }
  };
  const del = async (o) => { if (!window.confirm(`Delete ${o.name}?`)) return; try { notify((await api.delete(`/admin/outlets/${o.id}`)).data.message); load(); } catch (e) { notify(errMsg(e), 'err'); } };
  const toggle = async (o) => { try { await api.put(`/admin/outlets/${o.id}`, { ...o, is_active: !o.is_active }); load(); } catch (e) { notify(errMsg(e), 'err'); } };
  return (
    <>
      <div className="row between"><h1>Outlets</h1><button className="btn" onClick={() => { setErr(''); setF(blank); }}>Add outlet</button></div>
      <div className="table-wrap"><table><thead><tr><th></th><th>Outlet</th><th>Address</th><th>Hours</th><th>Rating</th><th>Products</th><th>Availability</th><th></th></tr></thead><tbody>
        {rows.map((o) => <tr key={o.id}><td><img className="thumb" src={imgUrl(o.image)} alt="" onError={(e) => (e.currentTarget.style.visibility = 'hidden')} /></td><td><b>{o.name}</b><div className="muted small">{o.delivery_minutes} min delivery</div></td><td>{o.address}, {o.city}</td><td>{hours(o)}<div>{o.is_open ? <span className="tag">Open</span> : <span className="tag red">Closed</span>}</div></td><td>{o.rating} ({o.review_count})</td><td>{o.product_count}</td>
          <td><button className={`btn sm ${o.is_active ? '' : 'ghost'}`} onClick={() => toggle(o)}>{o.is_active ? 'Available' : 'Unavailable'}</button></td>
          <td><div className="row"><button className="btn ghost sm" onClick={() => { setErr(''); setF({ ...o, description: o.description || '', phone: o.phone || '', image: o.image || '' }); }}>Edit</button><button className="btn danger sm" onClick={() => del(o)}>Delete</button></div></td></tr>)}
      </tbody></table></div>
      {f && <div className="modal-bg"><form className="modal" onSubmit={save}>
        <h2>{f.id ? 'Edit outlet' : 'Add outlet'}</h2>
        {err && <div className="alert err">{err}</div>}
        <div className="field"><label>Outlet name</label><input required minLength={2} value={f.name} onChange={on('name')} /></div>
        <div className="field"><label>Description</label><textarea rows={2} value={f.description} onChange={on('description')} /></div>
        <div className="field"><label>Address</label><input required minLength={5} value={f.address} onChange={on('address')} /></div>
        <div className="grid2">
          <div className="field"><label>City</label><input required value={f.city} onChange={on('city')} /></div>
          <div className="field"><label>Phone</label><input value={f.phone} onChange={on('phone')} /></div>
          <div className="field"><label>Opens at</label><input type="time" required value={f.opens_at} onChange={on('opens_at')} /></div>
          <div className="field"><label>Closes at</label><input type="time" required value={f.closes_at} onChange={on('closes_at')} /></div>
          <div className="field"><label>Delivery time (minutes)</label><input type="number" min="5" max="240" required value={f.delivery_minutes} onChange={on('delivery_minutes')} /></div>
        </div>
        <div className="field"><label>Image URL</label><input value={f.image} onChange={on('image')} /></div>
        <div className="field row"><input type="file" accept="image/jpeg,image/png,image/webp" onChange={upload} />{f.image && <img className="thumb" src={imgUrl(f.image)} alt="" />}</div>
        <label className="row" style={{ fontWeight: 400 }}><input type="checkbox" checked={f.is_active} onChange={(e) => setF({ ...f, is_active: e.target.checked })} /> Outlet is available for orders</label>
        <div className="row" style={{ marginTop: 14 }}><button className="btn">Save outlet</button><button type="button" className="btn ghost" onClick={() => setF(null)}>Cancel</button></div>
      </form></div>}
    </>
  );
}
