
import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [status, setStatus] = useState("Connecting...");
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("http://localhost:8000/health")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend response error");
        }
        return response.json();
      })
      .then((data) => {
        setStatus(data.status);
      })
      .catch((err) => {
        setError(err.message);
        setStatus("Disconnected");
      });
  }, []);

  return (
    <div>
      <h1>Chaos Kitchen</h1>
      <h2>Backend Connection</h2>
      <p>Status: {status}</p>
      {error && <p>Error: {error}</p>}
    </div>
  );
}

export default App;
