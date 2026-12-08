import { useState } from 'react';
import { Link, useSearchParams, useNavigate } from 'react-router-dom';
import { api, errMsg } from '../api';

export default function ForgotPassword() {
  const [sp] = useSearchParams();
  const token = sp.get('token');
  const nav = useNavigate();
  const [email, setEmail] = useState('');
  const [pw, setPw] = useState('');
  const [msg, setMsg] = useState(null);
  const submit = async (e) => {
    e.preventDefault(); setMsg(null);
    try {
      const { data } = token ? await api.post('/auth/reset-password', { token, password: pw }) : await api.post('/auth/forgot-password', { email });
      setMsg({ type: 'ok', text: data.message });
      if (token) setTimeout(() => nav('/login'), 1500);
    } catch (e2) { setMsg({ type: 'err', text: errMsg(e2) }); }
  };
  return (
    <form className="card pad auth-box" onSubmit={submit}>
      <h1>{token ? 'Set a new password' : 'Forgot password'}</h1>
      {msg && <div className={`alert ${msg.type}`}>{msg.text}</div>}
      {token ? <div className="field"><label>New password</label><input type="password" required minLength={8} value={pw} onChange={(e) => setPw(e.target.value)} /></div>
        : <><p className="muted small">Enter your account email and we will send you a reset link.</p><div className="field"><label>Email</label><input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></div></>}
      <button className="btn block">{token ? 'Update password' : 'Send reset link'}</button>
      <p className="small center"><Link to="/login" style={{ color: 'var(--green)' }}>Back to login</Link></p>
    </form>
  );
}
