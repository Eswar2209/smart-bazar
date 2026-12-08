import { useEffect, useState } from 'react';
import { api, errMsg, money, imgUrl } from '../../api';
import { useApp } from '../../context';

const blank = { name: '', description: '', price: '', discount_price: '', image: '', unit: '1 pc', stock: 0, category_id: '', outlet_id: '', is_active: true };

export default function ProductsManagement() {
  const { notify } = useApp();
  const [rows, setRows] = useState([]);
  const [cats, setCats] = useState([]);
  const [outs, setOuts] = useState([]);
  const [q, setQ] = useState('');
  const [f, setF] = useState(null);
  const [err, setErr] = useState('');
  const load = () => api.get('/admin/products', { params: { q: q || undefined } }).then((r) => setRows(r.data));
  useEffect(() => { api.get('/categories').then((r) => setCats(r.data)); api.get('/admin/outlets').then((r) => setOuts(r.data)); }, []);
  useEffect(() => { const t = setTimeout(load, 250); return () => clearTimeout(t); }, [q]); // eslint-disable-line
  const on = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const upload = async (e) => {
    const file = e.target.files[0]; if (!file) return;
    const fd = new FormData(); fd.append('file', file);
    try { setF({ ...f, image: (await api.post('/admin/upload', fd)).data.url }); } catch (e2) { setErr(errMsg(e2)); }
  };
  const save = async (e) => {
    e.preventDefault(); setErr('');
    const body = { ...f, price: Number(f.price), discount_price: f.discount_price === '' ? null : Number(f.discount_price), stock: Number(f.stock), category_id: Number(f.category_id), outlet_id: Number(f.outlet_id), image: f.image || null };
    try { f.id ? await api.put(`/admin/products/${f.id}`, body) : await api.post('/admin/products', body); notify('Product saved'); setF(null); load(); } catch (e2) { setErr(errMsg(e2)); }
  };
  const del = async (p) => { if (!window.confirm(`Delete ${p.name}?`)) return; try { notify((await api.delete(`/admin/products/${p.id}`)).data.message); load(); } catch (e) { notify(errMsg(e), 'err'); } };
  return (
    <>
      <div className="row between wrap"><h1>Products</h1><div className="row"><input style={{ maxWidth: 240 }} placeholder="Search products" value={q} onChange={(e) => setQ(e.target.value)} /><button className="btn" onClick={() => { setErr(''); setF({ ...blank, category_id: cats[0]?.id || '', outlet_id: outs[0]?.id || '' }); }}>Add product</button></div></div>
      <div className="table-wrap"><table><thead><tr><th></th><th>Product</th><th>Category</th><th>Outlet</th><th>Price</th><th>Stock</th><th>Status</th><th></th></tr></thead><tbody>
        {rows.map((p) => <tr key={p.id}><td><img className="thumb" src={imgUrl(p.image)} alt="" onError={(e) => (e.currentTarget.style.visibility = 'hidden')} /></td><td><b>{p.name}</b><div className="muted small">{p.unit}</div></td><td>{p.category_name}</td><td>{p.outlet_name}</td>
          <td>{money(p.final_price)}{p.discount_price && <span className="mrp">{money(p.price)}</span>}</td><td>{p.stock === 0 ? <span className="tag red">0</span> : p.stock}</td><td>{p.is_active ? <span className="tag">Active</span> : <span className="tag grey">Hidden</span>}</td>
          <td><div className="row"><button className="btn ghost sm" onClick={() => { setErr(''); setF({ ...p, discount_price: p.discount_price ?? '', description: p.description || '', image: p.image || '' }); }}>Edit</button><button className="btn danger sm" onClick={() => del(p)}>Delete</button></div></td></tr>)}
        {rows.length === 0 && <tr><td colSpan={8} className="muted">No products.</td></tr>}
      </tbody></table></div>
      {f && <div className="modal-bg"><form className="modal" onSubmit={save}>
        <h2>{f.id ? 'Edit product' : 'Add product'}</h2>
        {err && <div className="alert err">{err}</div>}
        <div className="field"><label>Name</label><input required minLength={2} value={f.name} onChange={on('name')} /></div>
        <div className="field"><label>Description</label><textarea rows={2} value={f.description} onChange={on('description')} /></div>
        <div className="grid2">
          <div className="field"><label>Price ({'\u20B9'})</label><input type="number" step="0.01" min="0.01" required value={f.price} onChange={on('price')} /></div>
          <div className="field"><label>Discount price ({'\u20B9'}, optional)</label><input type="number" step="0.01" min="0" value={f.discount_price} onChange={on('discount_price')} /></div>
          <div className="field"><label>Stock</label><input type="number" min="0" required value={f.stock} onChange={on('stock')} /></div>
          <div className="field"><label>Unit</label><input value={f.unit} onChange={on('unit')} placeholder="1 kg" /></div>
          <div className="field"><label>Category</label><select required value={f.category_id} onChange={on('category_id')}>{cats.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select></div>
          <div className="field"><label>Outlet</label><select required value={f.outlet_id} onChange={on('outlet_id')}>{outs.map((o) => <option key={o.id} value={o.id}>{o.name}</option>)}</select></div>
        </div>
        <div className="field"><label>Image URL</label><input value={f.image} onChange={on('image')} placeholder="https://... or upload below" /></div>
        <div className="field row"><input type="file" accept="image/jpeg,image/png,image/webp" onChange={upload} />{f.image && <img className="thumb" src={imgUrl(f.image)} alt="" />}</div>
        <label className="row" style={{ fontWeight: 400 }}><input type="checkbox" checked={f.is_active} onChange={(e) => setF({ ...f, is_active: e.target.checked })} /> Visible in store</label>
        <div className="row" style={{ marginTop: 14 }}><button className="btn">Save product</button><button type="button" className="btn ghost" onClick={() => setF(null)}>Cancel</button></div>
      </form></div>}
    </>
  );
}
