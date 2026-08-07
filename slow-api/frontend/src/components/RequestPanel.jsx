import React, { useEffect, useState } from "react";
import { api } from "../api.js";

export default function RequestPanel({ users, onResult }) {
  const [userId, setUserId] = useState("");
  const [limit, setLimit] = useState(10);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (users.length && !userId) setUserId(users[0].id);
  }, [users, userId]);

  async function fetchOne() {
    const { status, ms, data } = await api.getRecommendations(userId, Number(limit));
    onResult({
      userId,
      limit: Number(limit),
      ms,
      cached: data.cached ?? null,
      status,
      at: new Date().toLocaleTimeString(),
    });
  }

  async function repeat(times, concurrent) {
    setBusy(true);
    try {
      if (concurrent) {
        await Promise.all(Array.from({ length: times }, fetchOne));
      } else {
        for (let i = 0; i < times; i++) await fetchOne();
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="card">
      <h2>Request recommendations</h2>

      <label>User</label>
      <select value={userId} onChange={(e) => setUserId(e.target.value)}>
        {users.map((u) => (
          <option key={u.id} value={u.id}>{u.name}</option>
        ))}
      </select>

      <label>Limit</label>
      <input
        type="number"
        min="1"
        max="100"
        value={limit}
        onChange={(e) => setLimit(e.target.value)}
      />

      <p className="hint">
        Watch the latency column below as you repeat requests for the same user.
      </p>

      <div className="row" style={{ marginTop: 12 }}>
        <button className="primary" disabled={busy} onClick={() => repeat(1, false)}>
          Get recommendations
        </button>
      </div>
      <div className="row" style={{ marginTop: 8 }}>
        <button className="ghost" disabled={busy} onClick={() => repeat(5, false)}>
          Repeat ×5 (sequential)
        </button>
        <button className="ghost" disabled={busy} onClick={() => repeat(2, true)}>
          Fire ×2 at once
        </button>
      </div>
    </section>
  );
}
