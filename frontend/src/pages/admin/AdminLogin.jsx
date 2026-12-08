import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { api, errMsg } from '../../api';
import { useApp } from '../../context';

export default function AdminLogin() {
  const { admin, loginAdmin, ready } = useApp();
  const nav = useNavigate();
  const [f, setF] = useState({ email: '', password: '' });
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  if (ready && admin) return <Navigate to="/admin" replace />;
  const submit = async (e) => {
    e.preventDefault(); setBusy(true); setErr('');
    try { loginAdmin((await api.post('/auth/admin/login', f)).data); nav('/admin', { replace: true }); }
    catch (e2) { setErr(errMsg(e2)); setBusy(false); }
  };
  return (
    <div style={{ background: '#14301a', minHeight: '100vh', padding: 16 }}>
      <form className="card pad auth-box" onSubmit={submit}>
        <div className="logo" style={{ marginBottom: 6 }}>Smart<span>Bazar</span> Admin</div>
        <p className="muted small">Authorised staff only. Customers should use the <a href="/login" style={{ color: 'var(--green)' }}>customer login</a>.</p>
        {err && <div className="alert err">{err}</div>}
        <div className="field"><label>Admin email</label><input type="email" required value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} autoComplete="username" /></div>
        <div className="field"><label>Password</label><input type="password" required value={f.password} onChange={(e) => setF({ ...f, password: e.target.value })} autoComplete="current-password" /></div>
        <button className="btn block" disabled={busy}>{busy ? 'Signing in...' : 'Sign in'}</button>
      </form>
    </div>
  );
}
