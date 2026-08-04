import React, { useEffect, useState } from "react";
import { api } from "../api.js";

/*
  === OPTIONAL FRONTEND TASK ===============================================
  The buttons stay enabled while a request is in flight, so an impatient
  double-click can fire two requests from the client. The `submitting` state
  below is declared but never used — wire it up to disable the submit button
  while a request is pending, so the client can't accidentally double-submit.

  The "Send twice" button deliberately fires two concurrent requests so you
  can demo the bug — leave that as-is.
  =========================================================================
*/

export default function OrderForm({ customers, products, onChanged }) {
  const [customerId, setCustomerId] = useState("");
  const [sku, setSku] = useState("");
  const [qty, setQty] = useState(1);
  const [submitting, setSubmitting] = useState(false); // TODO(optional task): use me
  const [log, setLog] = useState("ready.");

  useEffect(() => {
    if (customers.length && !customerId) setCustomerId(customers[0].id);
  }, [customers, customerId]);
  useEffect(() => {
    if (products.length && !sku) setSku(products[0].sku);
  }, [products, sku]);

  const body = () => ({
    customerId,
    items: [{ sku, qty: Number(qty) }],
  });

  async function placeOrder(times) {
    setLog(times === 2 ? "sending the SAME request twice…\n" : "placing order…\n");
    const results = await Promise.all(
      Array.from({ length: times }, () => api.createOrder(body()))
    );

    let text = "";
    for (let i = 0; i < results.length; i++) {
      const { status, data } = results[i];
      const id = data.orderId ? data.orderId.slice(0, 8) : JSON.stringify(data);
      text += `#${i + 1} → ${status} order=${id}\n`;
    }
    if (times === 2) {
      const ids = new Set(results.map((r) => r.data.orderId));
      text += ids.size === 1
        ? "✅ the same order came back both times.\n"
        : "❌ two separate orders were created (customer charged twice).\n";
    }
    setLog((prev) => prev + text);
    await onChanged();
  }

  async function reset() {
    await api.reset();
    setLog("reset.\n");
    await onChanged();
  }

  return (
    <section className="card">
      <h2>Place an order</h2>

      <label>Customer</label>
      <select value={customerId} onChange={(e) => setCustomerId(e.target.value)}>
        {customers.map((c) => (
          <option key={c.id} value={c.id}>{c.name}</option>
        ))}
      </select>

      <label>Product</label>
      <select value={sku} onChange={(e) => setSku(e.target.value)}>
        {products.map((p) => (
          <option key={p.sku} value={p.sku}>
            {p.name} — ${(p.price_cents / 100).toFixed(2)}
          </option>
        ))}
      </select>

      <label>Quantity</label>
      <input
        type="number"
        min="1"
        value={qty}
        onChange={(e) => setQty(e.target.value)}
      />

      <p className="hint">
        “Send twice” fires the same request twice to simulate a retry.
      </p>

      <div className="row" style={{ marginTop: 12 }}>
        <button className="primary" onClick={() => placeOrder(1)}>
          Place order
        </button>
        <button className="danger" onClick={() => placeOrder(2)}>
          Send twice (retry)
        </button>
      </div>
      <div className="row" style={{ marginTop: 8 }}>
        <button className="ghost" onClick={reset}>
          Reset orders &amp; charges
        </button>
      </div>

      <pre className="log">{log}</pre>
    </section>
  );
}
