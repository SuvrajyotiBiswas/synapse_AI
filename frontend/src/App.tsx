import { useState } from "react";

export default function App() {
  const [status, setStatus] = useState("Not checked");

  async function checkBackend() {
    try {
      const response = await fetch(
        "http://127.0.0.1:8000/api/health"
      );
      if (!response.ok) throw new Error("Unavailable");
      const data = await response.json();
      setStatus(data.status === "ok" ? "Online" : "Unavailable");
    } catch {
      setStatus("Offline");
    }
  }

  return (
    <main>
      <span className="version">VERSION 0.1</span>
      <h1>SYNAPSE</h1>
      <h2>Connecting the Unconnected</h2>
      <p>Scientific Innovation Platform</p>
      <section>
        <h3>Basic Application</h3>
        <p>Backend status: {status}</p>
        <button onClick={checkBackend}>
          Check Backend
        </button>
        <p>AI integration is not enabled in this version.</p>
      </section>
    </main>
  );
}
