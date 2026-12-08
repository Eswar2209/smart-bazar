import { useState } from 'react';
import { api, errMsg, dt } from '../api';
import { useApp } from '../context';

// mode="display": customer sees their OTP + warning.  mode="verify": admin verification form.
export default function OTPVerification({ mode, delivery, orderId, onChange, presetOrder = '' }) {
  const { notify } = useApp();
  const [orderNo, setOrderNo] = useState(presetOrder);
  const [otp, setOtp] = useState('');
  const [msg, setMsg] = useState(null);
  const [busy, setBusy] = useState(false);

  if (mode === 'verify') {
    const verify = async (e) => {
      e.preventDefault(); setBusy(true); setMsg(null);
      try {
        const { data } = await api.post('/admin/delivery/verify', { order_number: orderNo.trim(), otp });
        setMsg({ type: 'ok', text: data.message }); setOtp(''); onChange && onChange();
      } catch (err) { setMsg({ type: 'err', text: errMsg(err) }); }
      setBusy(false);
    };
    return (
      <form onSubmit={verify} className="card pad">
        <h3>Verify delivery OTP</h3>
        <p className="muted small">Ask the customer for the 6-digit OTP only after handing over the order.</p>
        {msg && <div className={`alert ${msg.type}`}>{msg.text}</div>}
        <div className="grid2">
          <div className="field"><label>Order ID</label><input value={orderNo} onChange={(e) => setOrderNo(e.target.value)} placeholder="e.g. SB260101AB12CD" required /></div>
          <div className="field"><label>Customer OTP</label><input value={otp} onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))} inputMode="numeric" placeholder="6 digits" required pattern="\d{6}" autoComplete="off" /></div>
        </div>
        <button className="btn" disabled={busy || otp.length !== 6}>{busy ? 'Verifying...' : 'Verify OTP'}</button>
      </form>
    );
  }

  if (!delivery) return null;
  const resend = async () => {
    try { const { data } = await api.post(`/delivery/${orderId}/resend`); notify(data.message); onChange && onChange(); } catch (e) { notify(errMsg(e), 'err'); }
  };
  if (delivery.verified) return <div className="alert ok"><b>Delivery verified.</b> Your OTP was confirmed on {dt(delivery.verified_at)} and the order was marked as delivered.</div>;
  if (delivery.otp) return (
    <div className="otp-box">
      <div className="small"><b>Your delivery OTP</b></div>
      <div className="otp-code">{delivery.otp}</div>
      <div className="alert warn" style={{ marginTop: 10, textAlign: 'left' }}>Do not share this OTP with anyone until you have received your order. Give it to the delivery person only after you have received your items.</div>
      {delivery.can_resend && <button className="btn ghost sm" onClick={resend}>Generate a new OTP</button>}
    </div>
  );
  if (delivery.locked || delivery.expired) return (
    <div className="alert err">{delivery.locked ? 'Too many wrong attempts were made.' : 'Your OTP has expired.'} {delivery.can_resend ? <button className="btn sm" onClick={resend}>Get a new OTP</button> : 'Please contact support.'}</div>
  );
  return <div className="alert warn">Delivery verification: your 6-digit OTP will appear here once the order is out for delivery.</div>;
}
