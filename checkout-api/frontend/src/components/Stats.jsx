import React from "react";

export default function Stats({ orders, charges }) {
  const doubleCharged = charges.count > orders.length;
  return (
    <>
      <h2>State</h2>
      <div className="stats">
        <div className="stat">
          <div className="n">{orders.length}</div>
          <div className="l">orders</div>
        </div>
        <div className="stat">
          <div className="n warn">{charges.count}</div>
          <div className="l">charges</div>
        </div>
      </div>
      <div className={doubleCharged ? "hint warn" : "hint"}>
        {doubleCharged
          ? `⚠ ${charges.count} charges for ${orders.length} orders — someone got double-charged.`
          : "charges == orders. Looking healthy."}
      </div>
    </>
  );
}
