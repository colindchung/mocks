import React, { useEffect, useState } from "react";
import { api } from "./api.js";
import RequestPanel from "./components/RequestPanel.jsx";
import Timeline from "./components/Timeline.jsx";
import Stats from "./components/Stats.jsx";

export default function App() {
  const [users, setUsers] = useState([]);
  const [log, setLog] = useState([]); // { userId, limit, ms, cached, status, at }

  useEffect(() => {
    api.getUsers().then(setUsers);
  }, []);

  function record(entry) {
    setLog((prev) => [entry, ...prev].slice(0, 30));
  }

  return (
    <div className="page">
      <header>
        <h1>Recommendations</h1>
        <p>Personalized product recommendations, computed live.</p>
      </header>

      <main>
        <RequestPanel users={users} onResult={record} />
        <section className="card">
          <Stats log={log} />
          <Timeline log={log} />
        </section>
      </main>
    </div>
  );
}
