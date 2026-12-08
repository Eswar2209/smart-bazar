import { useEffect, useState } from "react";
import { api, money } from "../api.js";
import { useApp } from "../App.jsx";
import { Tracker } from "./Account.jsx";

const STATUSES = ["Placed", "Packed", "Out for Delivery", "Delivered", "Cancelled"];
const blank = { name: "", category: "", price: "", unit: "1 pc", stock: 50, image: "", description: "" };

export default function Admin() {
  const { notify } = useApp();
  const [tab, setTab] = useState("dashboard");
  const [stats, setStats] = useState(null);
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [custs, setCusts] = useState([]);
  const [form, setForm] = useState(blank);
  const [editing, setEditing] = useState(null);

  const load = () => {
    api("/admin/stats").then(setStats); api("/products").then(setProducts);
    api("/admin/orders").then(setOrders); api("/admin/customers").then(setCusts);
  };
  useEffect(load, []);

  const save = async (e) => {
    e.preventDefault();
    const body = { ...form, price: Number(form.price), stock: Number(form.stock) };
    try { await api(editing ? `/products/${editing}` : "/products", { method: editing ? "PUT" : "POST", body });
      setForm(blank); setEditing(null); load(); notify("Product saved"); } catch (e) { notify(e.message); }
  };
  const del = async (id) => { if (confirm("Delete this product?")) { await api(`/products/${id}`, { method: "DELETE" }); load(); } };
  const setStatus = async (id, status) => { await api(`/admin/orders/${id}/status`, { method: "PUT", body: { status } }); load(); };
  const f = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  const max = Math.max(1, ...(stats?.daily.map((d) => d.total) || [1]));

  return (
    <div>
      <div className="chips">{["dashboard", "products", "orders", "customers"].map((t) =>
        <button key={t} className={tab === t ? "chip on" : "chip"} onClick={() => setTab(t)}>{t[0].toUpperCase() + t.slice(1)}</button>)}</div>

      {tab === "dashboard" && stats && <>
        <div className="stats">
          <div className="card stat"><span>Revenue</span><b>{money(stats.revenue)}</b></div>
          <div className="card stat"><span>Orders</span><b>{stats.orders}</b></div>
          <div className="card stat"><span>Customers</span><b>{stats.customers}</b></div>
          <div className="card stat"><span>Products</span><b>{stats.products}</b></div></div>
        <div className="two">
          <div className="card"><h3>Sales – last 7 days</h3><div className="bars">
            {stats.daily.map((d) => <div key={d.date} className="bar"><small>{money(d.total)}</small><div style={{ height: (d.total / max) * 120 + 4 }} /><small>{d.date.slice(5)}</small></div>)}</div></div>
          <div className="card"><h3>Top products</h3>{!stats.top_products.length && <p className="muted">No sales yet.</p>}
            {stats.top_products.map((p) => <div className="sum" key={p.name}><span>{p.name}</span><b>{p.qty} sold</b></div>)}
            <h3>Orders by status</h3>{Object.entries(stats.by_status).map(([k, v]) => <div className="sum" key={k}><span>{k}</span><b>{v}</b></div>)}</div></div></>}

      {tab === "products" && <div className="two">
        <div className="card scroll"><table><thead><tr><th>Photo</th><th>Name</th><th>Category</th><th>Price</th><th>Stock</th><th></th></tr></thead><tbody>
          {products.map((p) => <tr key={p.id}><td>{p.image?.startsWith("http") ? <img className="table-product-image" src={p.image} alt="" /> : p.image}</td><td>{p.name}</td><td>{p.category}</td><td>{money(p.price)}</td><td>{p.stock}</td>
            <td><button className="link" onClick={() => { setEditing(p.id); setForm(p); }}>Edit</button> <button className="link err" onClick={() => del(p.id)}>Delete</button></td></tr>)}</tbody></table></div>
        <form className="card" onSubmit={save}><h3>{editing ? "Edit" : "Add"} product</h3>
          <input placeholder="Name" value={form.name} onChange={f("name")} required />
          <input placeholder="Category" value={form.category} onChange={f("category")} required />
          <input type="number" step="0.01" placeholder="Price" value={form.price} onChange={f("price")} required />
          <input placeholder="Unit (e.g. 1 kg)" value={form.unit} onChange={f("unit")} />
          <input type="number" placeholder="Stock" value={form.stock} onChange={f("stock")} />
          <input type="url" placeholder="Product image URL" value={form.image} onChange={f("image")} />
          <input placeholder="Description" value={form.description} onChange={f("description")} />
          <button className="btn">{editing ? "Update" : "Add product"}</button>
          {editing && <button type="button" className="btn ghost" onClick={() => { setEditing(null); setForm(blank); }}>Cancel</button>}</form></div>}

      {tab === "orders" && orders.map((o) => <div className="card order" key={o.id}>
        <div className="row"><b>#{o.id} · {o.customer}</b><b>{money(o.total)}</b>
          <select value={o.status} onChange={(e) => setStatus(o.id, e.target.value)}>{STATUSES.map((s) => <option key={s}>{s}</option>)}</select></div>
        <Tracker status={o.status} />
        <p className="small">{o.items.map((i) => `${i.name} × ${i.qty}`).join(", ")}</p>
        {o.discount_amount > 0 && <p className="small muted">{o.coupon_code} · First-order saving {money(o.discount_amount)}</p>}
        <p className="small muted">Delivery: {o.address} · Payment: {o.payment_method} ({o.payment_status})</p></div>)}
      {tab === "orders" && !orders.length && <p className="center muted">No orders yet.</p>}

      {tab === "customers" && <div className="card scroll"><table><thead><tr><th>Name</th><th>Email</th><th>Phone</th><th>Orders</th><th>Spent</th><th>Joined</th></tr></thead><tbody>
        {custs.map((c) => <tr key={c.id}><td>{c.name}</td><td>{c.email}</td><td>{c.phone}</td><td>{c.orders}</td><td>{money(c.spent)}</td><td>{c.joined}</td></tr>)}</tbody></table></div>}
    </div>
  );
}
