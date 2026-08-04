import React from "react";
import { money } from "../api.js";

export default function OrderList({ orders }) {
  return (
    <>
      <h2 style={{ marginTop: 16 }}>Recent orders</h2>
      <ul className="orders">
        {orders.length === 0 && <li className="muted">No orders yet.</li>}
        {orders.map((o) => (
          <li key={o.orderId}>
            <code>{o.orderId.slice(0, 8)}</code> — {money(o.total_cents)} · {o.status}
          </li>
        ))}
      </ul>
    </>
  );
}
