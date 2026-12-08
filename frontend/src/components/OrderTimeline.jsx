import { STATUS, STEPS } from '../api';

export default function OrderTimeline({ status }) {
  if (status === 'cancelled') return <div className="alert err">This order was cancelled.</div>;
  const cur = STEPS.indexOf(status);
  return (
    <div className="timeline" role="list">
      {STEPS.map((s, i) => (
        <div key={s} role="listitem" className={`tl-step ${i < cur || status === 'delivered' ? 'done' : ''} ${i === cur && status !== 'delivered' ? 'current' : ''}`}>
          <div className="tl-dot">{i <= cur ? '\u2713' : i + 1}</div>{STATUS[s]}
        </div>
      ))}
    </div>
  );
}
