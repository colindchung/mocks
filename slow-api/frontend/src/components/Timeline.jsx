import React from "react";

export default function Timeline({ log }) {
  return (
    <>
      <h2 style={{ marginTop: 16 }}>Recent requests</h2>
      <ul className="orders">
        {log.length === 0 && <li className="muted">No requests yet.</li>}
        {log.map((entry, i) => (
          <li key={i}>
            <code>{entry.at}</code> — user <code>{entry.userId}</code>, limit {entry.limit} ·{" "}
            <strong>{entry.ms.toFixed(0)}ms</strong>
            {entry.cached === true && <span className="badge good"> cached</span>}
            {entry.cached === false && <span className="badge">fresh</span>}
            {entry.status !== 200 && <span className="badge warn"> HTTP {entry.status}</span>}
          </li>
        ))}
      </ul>
    </>
  );
}
