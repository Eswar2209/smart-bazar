import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { api, errMsg } from '../api';
import { useApp } from '../context';

export default function CustomerLogin() {
  const { loginCustomer } = useApp();
  const nav = useNavigate();
  const loc = useLocation();
  const [f, setF] = useState({ email: '', password: '' });
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const submit = async (e) => {
    e.preventDefault(); setBusy(true); setErr('');
    try { loginCustomer((await api.post('/auth/login', f)).data); nav(loc.state?.from || '/', { replace: true }); }
    catch (e2) { setErr(errMsg(e2)); setBusy(false); }
  };
  return (
    <form className="card pad auth-box" onSubmit={submit}>
      <h1>Customer login</h1>
      {err && <div className="alert err">{err}</div>}
      <div className="field"><label>Email</label><input type="email" required autoComplete="email" value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} /></div>
      <div className="field"><label>Password</label><input type="password" required autoComplete="current-password" value={f.password} onChange={(e) => setF({ ...f, password: e.target.value })} /></div>
      <button className="btn block" disabled={busy}>{busy ? 'Logging in...' : 'Login'}</button>
      <p className="small row between" style={{ marginTop: 14 }}><Link to="/forgot-password" style={{ color: 'var(--green)' }}>Forgot password?</Link><span>New here? <Link to="/register" style={{ color: 'var(--green)', fontWeight: 600 }}>Create account</Link></span></p>
    </form>
  );
}
