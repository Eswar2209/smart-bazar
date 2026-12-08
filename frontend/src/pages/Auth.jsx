import { useState } from "react";
import { api } from "../api.js";
import { useApp } from "../App.jsx";

export default function Auth() {
  const { login } = useApp();
  const [mode, setMode] = useState("login");
  const [f, setF] = useState({ name: "", email: "", phone: "", password: "" });
  const [err, setErr] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault(); setErr("");
    try { login(await api(mode === "login" ? "/auth/login" : "/auth/register", { method: "POST", body: f })); }
    catch (e) { setErr(e.message); }
  };
  return (
    <form className="card auth" onSubmit={submit}>
      <h2>{mode === "login" ? "Welcome back" : "Create your account"}</h2>
      {mode === "register" && <><input placeholder="Full name" value={f.name} onChange={set("name")} required />
        <input placeholder="Phone" value={f.phone} onChange={set("phone")} /></>}
      <input type="email" placeholder="Email" value={f.email} onChange={set("email")} required />
      <input type="password" placeholder="Password (min 6)" value={f.password} onChange={set("password")} required />
      {err && <p className="err">{err}</p>}
      <button className="btn">{mode === "login" ? "Login" : "Register"}</button>
      <p className="muted">{mode === "login" ? "New here?" : "Already registered?"}{" "}
        <a href="#" onClick={(e) => { e.preventDefault(); setMode(mode === "login" ? "register" : "login"); }}>
          {mode === "login" ? "Create account" : "Login"}</a></p>
      <p className="muted small">Demo admin: admin@smartbazar.com / admin123</p>
    </form>
  );
}
