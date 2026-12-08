import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api, money } from "../api.js";
import { useApp } from "../App.jsx";

const STEPS = ["Placed", "Packed", "Out for Delivery", "Delivered"];
const blankAddress = { label: "Home", line1: "", city: "", pincode: "", phone: "" };
export function Tracker({ status }) {
  if (status === "Cancelled") return <div className="err">Order cancelled</div>;
  const at = STEPS.indexOf(status);
  return <div className="track">{STEPS.map((s, i) => <div key={s} className={i <= at ? "step done" : "step"}><i>{i <= at ? "✓" : i + 1}</i><span>{s}</span></div>)}</div>;
}

export default function Account() {
  const { user, setUser, notify } = useApp();
  const [sp, setSp] = useSearchParams();
  const tab = sp.get("tab") || "profile";
  const [profile, setProfile] = useState({ name: user.name, phone: user.phone || "" });
  const [addrs, setAddrs] = useState([]);
  const [orders, setOrders] = useState([]);
  const [a, setA] = useState(blankAddress);
  const [editingAddress, setEditingAddress] = useState(null);

  const load = () => { api("/addresses").then(setAddrs); api("/orders").then(setOrders); };
  useEffect(load, []);

  const saveProfile = async (e) => { e.preventDefault(); setUser(await api("/auth/me", { method: "PUT", body: profile })); notify("Profile updated"); };
  const addAddr = async (e) => {
    e.preventDefault();
    const editing = editingAddress !== null;
    try {
      await api(editing ? `/addresses/${editingAddress}` : "/addresses", { method: editing ? "PUT" : "POST", body: a });
      setA(blankAddress); setEditingAddress(null); load(); notify(editing ? "Address updated" : "Address saved");
    }
    catch (e) { notify(e.message); }
  };
  const editAddr = (x) => { setEditingAddress(x.id); setA({ label: x.label, line1: x.line1, city: x.city, pincode: x.pincode, phone: x.phone || "" }); };
  const cancelEdit = () => { setEditingAddress(null); setA(blankAddress); };
  const delAddr = async (id) => {
    await api(`/addresses/${id}`, { method: "DELETE" });
    if (editingAddress === id) cancelEdit();
    load();
  };

  return (
    <div>
      <div className="chips">{["profile", "addresses", "orders"].map((t) =>
        <button key={t} className={tab === t ? "chip on" : "chip"} onClick={() => setSp({ tab: t })}>{t[0].toUpperCase() + t.slice(1)}</button>)}</div>

      {tab === "profile" && <form className="card auth" onSubmit={saveProfile}>
        <h3>Profile</h3><input value={profile.name} onChange={(e) => setProfile({ ...profile, name: e.target.value })} required />
        <input value={user.email} disabled /><input placeholder="Phone" value={profile.phone} onChange={(e) => setProfile({ ...profile, phone: e.target.value })} />
        <button className="btn">Save</button></form>}

      {tab === "addresses" && <div className="two">
        <div className="card"><h3>Saved addresses</h3>{!addrs.length && <p className="muted">None yet.</p>}
          {addrs.map((x) => <div className="line address-line" key={x.id}><div className="grow"><b>{x.label}</b><div className="muted small">{x.line1}, {x.city} - {x.pincode}</div>
            <div className="muted small">Delivery phone: {x.phone || "Add a number before ordering"}</div></div>
            <button type="button" className="link" onClick={() => editAddr(x)}>{x.phone ? "Edit" : "Add phone"}</button>
            <button type="button" className="x" onClick={() => delAddr(x.id)}>✕</button></div>)}</div>
        <form className="card" onSubmit={addAddr}><h3>{editingAddress ? "Edit address" : "Add address"}</h3>
          <select value={a.label} onChange={(e) => setA({ ...a, label: e.target.value })}><option>Home</option><option>Work</option><option>Other</option></select>
          <input placeholder="Street / flat / area" value={a.line1} onChange={(e) => setA({ ...a, line1: e.target.value })} required />
          <input placeholder="City" value={a.city} onChange={(e) => setA({ ...a, city: e.target.value })} required />
          <input placeholder="Pincode" value={a.pincode} onChange={(e) => setA({ ...a, pincode: e.target.value })} required />
          <input type="tel" placeholder="Mobile number for delivery calls" value={a.phone} onChange={(e) => setA({ ...a, phone: e.target.value })} autoComplete="tel" required />
          <button className="btn">{editingAddress ? "Update address" : "Save address"}</button>
          {editingAddress && <button type="button" className="btn ghost" onClick={cancelEdit}>Cancel</button>}</form></div>}

      {tab === "orders" && <div>{!orders.length && <p className="center muted">No orders yet.</p>}
        {orders.map((o) => <div className="card order" key={o.id}>
          <div className="row"><b>Order #{o.id}</b><span className="muted small">{new Date(o.created_at).toLocaleString()}</span><b>{money(o.total)}</b></div>
          <Tracker status={o.status} />
          <p className="small">{o.items.map((i) => `${i.name} × ${i.qty}`).join(", ")}</p>
          {o.discount_amount > 0 && <p className="small muted">{o.coupon_code} · First-order saving {money(o.discount_amount)}</p>}
          <p className="small muted">Delivery: {o.address} · Payment: {o.payment_method} ({o.payment_status})</p></div>)}</div>}
    </div>
  );
}
