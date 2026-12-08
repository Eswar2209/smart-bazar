import { useEffect, useState } from "react";
import { api, money } from "../api.js";
import { useApp } from "../App.jsx";

export default function Shop() {
  const { addToCart } = useApp();
  const [products, setProducts] = useState([]);
  const [cats, setCats] = useState([]);
  const [search, setSearch] = useState("");
  const [cat, setCat] = useState("");
  const [open, setOpen] = useState(null);

  useEffect(() => { api("/categories").then(setCats); }, []);
  useEffect(() => {
    const t = setTimeout(() => api(`/products?search=${encodeURIComponent(search)}&category=${encodeURIComponent(cat)}`).then(setProducts), 200);
    return () => clearTimeout(t);
  }, [search, cat]);

  return (
    <>
      <section className="shop-intro">
        <div>
          <p className="eyebrow">SMART BAZAR · EVERYDAY GROCERIES</p>
          <h1>Good food for every day.</h1>
          <p className="intro-copy">Fresh picks, pantry essentials and bakery favourites for your home.</p>
        </div>
      </section>

      <div className="shop-tools">
        <label className="searchbox">
          <span className="search-label">Search</span>
          <input
            type="search"
            className="search"
            aria-label="Search products"
            placeholder="Search fruits, vegetables, pantry and more"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>
        <span className="muted small">{products.length} items</span>
      </div>

      <div className="category-bar" aria-label="Product categories">
        <button className={!cat ? "category-tab active" : "category-tab"} aria-pressed={!cat} onClick={() => setCat("")}>All products</button>
        {cats.map((c) => (
          <button key={c} className={cat === c ? "category-tab active" : "category-tab"} aria-pressed={cat === c} onClick={() => setCat(c)}>{c}</button>
        ))}
      </div>

      <div className="section-heading">
        <h2>{cat || "Shop all groceries"}</h2>
        <span className="muted small">Everyday prices · No surprises</span>
      </div>

      {!products.length && <p className="empty-state muted">No products found. Try a different search or category.</p>}
      <div className="grid">
        {products.map((p) => (
          <article className="card prod" key={p.id}>
            <button type="button" className="product-image" onClick={() => setOpen(p)} aria-label={`View ${p.name}`}>
              <img src={p.image} alt={p.name} loading="lazy" />
            </button>
            <div className="product-details">
              <span className="product-category">{p.category}</span>
              <h3><button type="button" className="product-title" onClick={() => setOpen(p)}>{p.name}</button></h3>
              <span className="muted small">{p.unit}</span>
              <div className="product-buy-row">
                <b className="product-price">{money(p.price)}</b>
                {p.stock > 0
                  ? <button className="btn sm" onClick={() => addToCart(p.id)}>Add</button>
                  : <span className="err small">Out of stock</span>}
              </div>
            </div>
          </article>
        ))}
      </div>

      {open && (
        <div className="modal" onClick={() => setOpen(null)}>
          <div className="card product-dialog" role="dialog" aria-modal="true" aria-labelledby="product-dialog-title" onClick={(e) => e.stopPropagation()}>
            <button type="button" className="dialog-close" aria-label="Close product details" onClick={() => setOpen(null)}>×</button>
            <div className="product-image modal-image"><img src={open.image} alt={open.name} /></div>
            <span className="product-category">{open.category}</span>
            <h2 id="product-dialog-title">{open.name}</h2>
            <p className="muted">{open.unit}</p>
            <p>{open.description}</p>
            <div className="product-buy-row">
              <b className="product-price">{money(open.price)}</b>
              <button className="btn" disabled={!open.stock} onClick={() => { addToCart(open.id); setOpen(null); }}>Add to cart</button>
            </div>
            <p className="small muted">{open.stock} in stock</p>
          </div>
        </div>
      )}
    </>
  );
}
