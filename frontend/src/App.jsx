import React, { useCallback, useEffect, useState } from "react";
import { api } from "./api.js";
import OrderForm from "./components/OrderForm.jsx";
import Stats from "./components/Stats.jsx";
import OrderList from "./components/OrderList.jsx";

export default function App() {
  const [customers, setCustomers] = useState([]);
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [charges, setCharges] = useState({ count: 0, charges: [] });

  const refresh = useCallback(async () => {
    const [o, c] = await Promise.all([api.getOrders(), api.getCharges()]);
    setOrders(o);
    setCharges(c);
  }, []);

  useEffect(() => {
    api.getCustomers().then(setCustomers);
    api.getProducts().then(setProducts);
    refresh();
  }, [refresh]);

  return (
    <div className="page">
      <header>
        <h1>☕ Checkout API — Idempotency Demo</h1>
        <p>Use “Send twice” to reproduce the double-charge bug you need to fix.</p>
      </header>

      <main>
        <OrderForm
          customers={customers}
          products={products}
          onChanged={refresh}
        />
        <section className="card">
          <Stats orders={orders} charges={charges} />
          <OrderList orders={orders} />
        </section>
      </main>
    </div>
  );
}
