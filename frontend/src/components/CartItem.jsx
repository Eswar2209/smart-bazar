import { api, money, errMsg } from '../api';
import { useApp } from '../context';
import SafeImg from './SafeImg';

export default function CartItem({ item }) {
  const { setCart, notify } = useApp();
  const setQty = async (q) => {
    try { setCart((await (q < 1 ? api.delete(`/cart/items/${item.id}`) : api.patch(`/cart/items/${item.id}`, { quantity: q }))).data); }
    catch (e) { notify(errMsg(e), 'err'); }
  };
  const remove = async () => { try { setCart((await api.delete(`/cart/items/${item.id}`)).data); } catch (e) { notify(errMsg(e), 'err'); } };
  return (
    <div className="cart-item">
      <SafeImg src={item.image} alt={item.name} />
      <div>
        <b>{item.name}</b><div className="muted small">{item.unit}</div>
        <div>{money(item.price)}{item.price < item.mrp && <span className="mrp">{money(item.mrp)}</span>}</div>
        {!item.available && <span className="tag red">Only {item.stock} in stock - reduce quantity</span>}
      </div>
      <div className="qty"><button aria-label="Decrease" onClick={() => setQty(item.quantity - 1)}>-</button><span>{item.quantity}</span><button aria-label="Increase" onClick={() => setQty(item.quantity + 1)}>+</button></div>
      <div className="right"><b>{money(item.price * item.quantity)}</b><br /><button className="btn danger sm" onClick={remove}>Remove</button></div>
    </div>
  );
}
