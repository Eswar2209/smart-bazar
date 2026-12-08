import { createContext, useContext, useEffect, useState, useCallback } from "react";
import { Routes, Route, Link, NavLink, Navigate, useNavigate } from "react-router-dom";
import { api } from "./api.js";
import Shop from "./pages/Shop.jsx";
import Auth from "./pages/Auth.jsx";
import Cart from "./pages/Cart.jsx";
import Account from "./pages/Account.jsx";
import Recipes from "./pages/Recipes.jsx";
import Admin from "./pages/Admin.jsx";
import Settings from "./pages/Settings.jsx";

const Ctx = createContext();
export const useApp = () => useContext(Ctx);

export default function App() {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);
  const [cart, setCart] = useState({ items: [], total: 0, count: 0 });
  const [toast, setToast] = useState("");
  const [theme, setTheme] = useState(() => {
    const saved = localStorage.getItem("sb_theme");
    return ["light", "dark", "custom"].includes(saved) ? saved : "light";
  });
  const [customAccent, setCustomAccent] = useState(() => {
    const saved = localStorage.getItem("sb_custom_accent");
    return saved && /^#[0-9a-f]{6}$/i.test(saved) ? saved : "#0c831f";
  });
  const nav = useNavigate();

  useEffect(() => {
    const root = document.documentElement;
    root.dataset.theme = theme === "dark" ? "dark" : "light";
    if (theme === "custom") root.style.setProperty("--g", customAccent);
    else root.style.removeProperty("--g");
  }, [theme, customAccent]);

  const setThemeMode = (mode) => {
    if (!["light", "dark", "custom"].includes(mode)) return;
    localStorage.setItem("sb_theme", mode);
    setTheme(mode);
  };
  const setAccentColor = (color) => {
    if (!/^#[0-9a-f]{6}$/i.test(color)) return;
    localStorage.setItem("sb_custom_accent", color);
    setCustomAccent(color);
  };
  const notify = (msg) => { setToast(msg); setTimeout(() => setToast(""), 2200); };
  const refreshCart = useCallback(async () => {
    try { setCart(await api("/cart")); } catch { setCart({ items: [], total: 0, count: 0 }); }
  }, []);

  useEffect(() => {
    if (!localStorage.getItem("sb_token")) return setReady(true);
    api("/auth/me").then((u) => { setUser(u); refreshCart(); })
      .catch(() => localStorage.removeItem("sb_token")).finally(() => setReady(true));
  }, [refreshCart]);

  const login = (data) => { localStorage.setItem("sb_token", data.token); setUser(data.user); refreshCart(); nav(data.user.is_admin ? "/admin" : "/"); };
  const logout = () => { localStorage.removeItem("sb_token"); setUser(null); setCart({ items: [], total: 0, count: 0 }); nav("/"); };

  const addToCart = async (pid, qty = 1) => {
    if (!user) { notify("Please login to add items"); return nav("/login"); }
    try { setCart(await api("/cart", { method: "POST", body: { product_id: pid, qty } })); notify("Added to cart"); }
    catch (e) { notify(e.message); }
  };

  if (!ready) return <div className="center">Loading…</div>;
  const guard = (el, admin) => !user ? <Navigate to="/login" /> : admin && !user.is_admin ? <Navigate to="/" /> : el;

  return (
    <Ctx.Provider value={{ user, setUser, cart, refreshCart, setCart, addToCart, notify, login, theme, setThemeMode, customAccent, setAccentColor }}>
      <div className="announcement">
        <span>Fruits · Vegetables · Dairy · Bakery</span>
        <strong>Free delivery on orders above ₹299</strong>
      </div>
      <header className="nav">
        <div className="nav-inner">
          <Link to="/" className="logo">Smart <span>Bazar</span></Link>
          <nav aria-label="Main navigation">
            <NavLink to="/" end>Shop</NavLink>
            <NavLink to="/recipes">Recipes</NavLink>
            <NavLink to="/settings">Settings</NavLink>
            {user && !user.is_admin && <NavLink to="/account">My Account</NavLink>}
            {user?.is_admin && <NavLink to="/admin">Admin</NavLink>}
            {user && !user.is_admin && <NavLink to="/cart" className="cartlink">Cart <b>{cart.count}</b></NavLink>}
            {user ? <button className="btn ghost" onClick={logout}>Logout</button>
                  : <NavLink to="/login" className="btn">Login</NavLink>}
          </nav>
        </div>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Shop />} />
          <Route path="/recipes" element={<Recipes />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/login" element={<Auth />} />
          <Route path="/cart" element={guard(<Cart />)} />
          <Route path="/account" element={guard(<Account />)} />
          <Route path="/admin" element={guard(<Admin />, true)} />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </main>
      <footer><span>Smart Bazar</span><span>Everyday groceries · Free delivery above ₹299</span></footer>
      {toast && <div className="toast">{toast}</div>}
    </Ctx.Provider>
  );
}
