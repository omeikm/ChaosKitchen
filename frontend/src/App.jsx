
import { useState } from "react";
import { createGame, startDraft, takeOffer, skipOffer } from "./api/game";
import HomePage from "./pages/HomePage";
import DraftPage from "./pages/DraftPage";
import GameHeader from "./components/GameHeader";
import "./App.css";

function App() {
  const [game, setGame] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleAction(action) {
    setLoading(true);
    setError("");

    try {
      const result = await action();
      setGame(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleCreateGame(event) {
    event?.preventDefault();
    await handleAction(() =>
      createGame(
        "A spicy red meat dish that gives me incredible strength.",
        3,
      )
    );
  }

  async function handleStartDraft() {
    await handleAction(() => startDraft(game.id));
  }

  async function handleTake() {
    await handleAction(() => takeOffer(game.id));
  }

  async function handleSkip() {
    await handleAction(() => skipOffer(game.id));
  }

  return (
    <main className="app">
      <GameHeader />

      {!game ? (
        <HomePage
          onStart={handleCreateGame}
          loading={loading}
          error={error}
        />
      ) : (
        <DraftPage
          game={game}
          loading={loading}
          error={error}
          onStart={handleStartDraft}
          onTake={handleTake}
          onSkip={handleSkip}
        />
      )}
    </main>
  );
}

export default App;
