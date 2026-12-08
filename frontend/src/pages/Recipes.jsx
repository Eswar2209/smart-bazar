import { useEffect, useState } from "react";
import { api, money } from "../api.js";
import { useApp } from "../App.jsx";
import { useNavigate } from "react-router-dom";

export default function Recipes() {
  const { addToCart, user, notify } = useApp();
  const nav = useNavigate();
  const [list, setList] = useState([]);
  const [sel, setSel] = useState(null);
  const [ings, setIngs] = useState([]);

  useEffect(() => { api("/recipes").then(setList); }, []);
  const pick = async (r) => { setSel(r); setIngs(await api(`/recipes/${encodeURIComponent(r.name)}/products`)); };
  const addAll = async () => {
    if (!user) { notify("Please login first"); return nav("/login"); }
    for (const i of ings) if (i.product) await addToCart(i.product.id);
    nav("/cart");
  };

  return (
    <>
      <section className="page-intro"><h1>Recipes</h1><p>Choose a recipe to see which ingredients are available in the shop.</p></section>
      <div className="grid recipe-list">{list.map((r) => (
        <button key={r.name} type="button" className={`card recipe-card${sel?.name === r.name ? " selected" : ""}`} onClick={() => pick(r)}>
          <span className="eyebrow">Recipe</span><h3>{r.name}</h3><p>{r.desc}</p>
        </button>
      ))}</div>
      {sel && <div className="card recipe-detail">
        <h2>{sel.name} · Ingredients</h2>
        {ings.map((i) => <div className="line" key={i.ingredient}>
          {i.product && <span className="cart-image"><img src={i.product.image} alt="" /></span>}
          <div className="grow">{i.product ? i.product.name : <span className="muted">{i.ingredient} (not available)</span>}</div>
          {i.product && <b>{money(i.product.price)}</b>}</div>)}
        <button className="btn" onClick={addAll}>Add available ingredients to cart</button></div>}
    </>
  );
}
