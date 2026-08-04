// Thin wrapper around the checkout API. Paths are same-origin and proxied to
// the backend by Vite (see vite.config.js).

async function json(res) {
  const data = await res.json().catch(() => ({}));
  return { status: res.status, data };
}

export const api = {
  getCustomers: () => fetch("/customers").then((r) => r.json()),
  getProducts: () => fetch("/products").then((r) => r.json()),
  getOrders: () => fetch("/orders").then((r) => r.json()),
  getCharges: () => fetch("/charges").then((r) => r.json()),

  createOrder: (body) =>
    fetch("/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }).then(json),

  reset: () => fetch("/reset", { method: "POST" }).then(json),
};

export const money = (cents) => "$" + (cents / 100).toFixed(2);
