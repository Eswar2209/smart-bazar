const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function api(path, { method = "GET", body } = {}) {
  const token = localStorage.getItem("sb_token");
  const res = await fetch(BASE + path, {
    method,
    headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    let d; try { d = (await res.json()).detail; } catch {}
    throw new Error(typeof d === "string" ? d : "Something went wrong");
  }
  return res.json();
}
export const money = (n) => "₹" + Number(n).toFixed(2).replace(/\.00$/, "");
