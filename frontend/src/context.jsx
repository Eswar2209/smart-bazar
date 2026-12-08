import { createContext, useContext, useEffect, useState, useCallback } from 'react';
import { api, errMsg } from './api';

const Ctx = createContext(null);
export const useApp = () => useContext(Ctx);

export function AppProvider({ children }) {
  const [user, setUser] = useState(null);
  const [admin, setAdmin] = useState(null);
  const [ready, setReady] = useState(false);
  const [cart, setCart] = useState({ items: [], count: 0, subtotal: 0, discount: 0, delivery_fee: 0, total: 0, outlet: null });
  const [city, setCityState] = useState(localStorage.getItem('sb_city') || '');
  const [toast, setToast] = useState(null);

  const notify = useCallback((msg, type = 'ok') => { setToast({ msg, type }); setTimeout(() => setToast(null), 3500); }, []);
  const setCity = (c) => { setCityState(c); localStorage.setItem('sb_city', c); };

  const refreshCart = useCallback(async () => {
    try { setCart((await api.get('/cart')).data); } catch { /* not logged in */ }
  }, []);

  useEffect(() => {
    (async () => {
      if (localStorage.getItem('sb_token')) {
        try { setUser((await api.get('/customers/me')).data); } catch { localStorage.removeItem('sb_token'); }
      }
      if (localStorage.getItem('sb_admin_token')) {
        try {
          // verify the stored admin token still works and belongs to an admin
          await api.get('/admin/stats');
          setAdmin(JSON.parse(localStorage.getItem('sb_admin_user') || 'null'));
        } catch { localStorage.removeItem('sb_admin_token'); localStorage.removeItem('sb_admin_user'); }
      }
      setReady(true);
    })();
  }, []);
  useEffect(() => { if (user) refreshCart(); else setCart((c) => ({ ...c, items: [], count: 0 })); }, [user, refreshCart]);

  const loginCustomer = (data) => { localStorage.setItem('sb_token', data.access_token); setUser(data.user); };
  const logoutCustomer = () => { localStorage.removeItem('sb_token'); setUser(null); };
  const loginAdmin = (data) => { localStorage.setItem('sb_admin_token', data.access_token); localStorage.setItem('sb_admin_user', JSON.stringify(data.user)); setAdmin(data.user); };
  const logoutAdmin = () => { localStorage.removeItem('sb_admin_token'); localStorage.removeItem('sb_admin_user'); setAdmin(null); };

  // returns true when added. Handles the single-outlet cart rule.
  const addToCart = async (product_id, quantity = 1) => {
    if (!user) return 'login';
    try {
      setCart((await api.post('/cart/items', { product_id, quantity })).data);
      notify('Added to cart');
      return true;
    } catch (e) {
      const d = e?.response?.data?.detail;
      if (d?.code === 'different_outlet') {
        if (window.confirm(d.message)) {
          setCart((await api.post('/cart/items', { product_id, quantity, replace: true })).data);
          notify('Cart updated');
          return true;
        }
        return false;
      }
      notify(errMsg(e), 'err');
      return false;
    }
  };

  return (
    <Ctx.Provider value={{ user, setUser, admin, ready, cart, setCart, refreshCart, city, setCity, toast, notify,
      loginCustomer, logoutCustomer, loginAdmin, logoutAdmin, addToCart }}>
      {children}
    </Ctx.Provider>
  );
}
