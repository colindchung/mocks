import React from "react";

export default function Stats({ log }) {
  const count = log.length;
  const avgMs = count ? log.reduce((sum, e) => sum + e.ms, 0) / count : 0;
  const lastMs = count ? log[0].ms : null;
  const hits = log.filter((e) => e.cached === true).length;

  return (
    <>
      <h2>State</h2>
      <div className="stats">
        <div className="stat">
          <div className="n">{count}</div>
          <div className="l">requests</div>
        </div>
        <div className="stat">
          <div className="n">{lastMs === null ? "—" : `${lastMs.toFixed(0)}ms`}</div>
          <div className="l">last latency</div>
        </div>
        <div className="stat">
          <div className="n">{count ? `${avgMs.toFixed(0)}ms` : "—"}</div>
          <div className="l">avg latency</div>
        </div>
        <div className="stat">
          <div className="n">{hits}</div>
          <div className="l">marked cached</div>
        </div>
      </div>
    </>
  );
}
