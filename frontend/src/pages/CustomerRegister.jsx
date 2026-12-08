import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api, errMsg } from '../api';
import { useApp } from '../context';

export default function CustomerRegister() {
  const { loginCustomer } = useApp();
  const nav = useNavigate();
  const [f, setF] = useState({ name: '', email: '', phone: '', password: '', confirm: '' });
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const on = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const submit = async (e) => {
    e.preventDefault(); setErr('');
    if (f.password !== f.confirm) return setErr('Passwords do not match');
    setBusy(true);
    try { const { confirm, ...body } = f; loginCustomer((await api.post('/auth/register', body)).data); nav('/'); }
    catch (e2) { setErr(errMsg(e2)); setBusy(false); }
  };
  return (
    <form className="card pad auth-box" onSubmit={submit}>
      <h1>Create your account</h1>
      {err && <div className="alert err">{err}</div>}
      <div className="field"><label>Full name</label><input required minLength={2} value={f.name} onChange={on('name')} autoComplete="name" /></div>
      <div className="field"><label>Email</label><input type="email" required value={f.email} onChange={on('email')} autoComplete="email" /></div>
      <div className="field"><label>Phone number</label><input required value={f.phone} onChange={on('phone')} inputMode="tel" placeholder="10-digit mobile" autoComplete="tel" /></div>
      <div className="field"><label>Password</label><input type="password" required minLength={8} value={f.password} onChange={on('password')} autoComplete="new-password" /><span className="small muted">At least 8 characters with letters and numbers.</span></div>
      <div className="field"><label>Confirm password</label><input type="password" required value={f.confirm} onChange={on('confirm')} autoComplete="new-password" /></div>
      <button className="btn block" disabled={busy}>{busy ? 'Creating account...' : 'Register'}</button>
      <p className="small center">Already registered? <Link to="/login" style={{ color: 'var(--green)', fontWeight: 600 }}>Login</Link></p>
    </form>
  );
}
