
import { useRef, useState } from "react";
import {
  createGame,
  startDraft,
  takeOffer,
  skipOffer,
  startExchange,
  exchangeIngredient,
  skipExchange,
} from "./api/game";
import HomePage from "./pages/HomePage";
import DraftPage from "./pages/DraftPage";
import ExchangePage from "./pages/ExchangePage";
import GameHeader from "./components/GameHeader";
import "./App.css";

function App() {
  const [game, setGame] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const exchangeStartedFor = useRef(null);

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
    await handleAction(() => createGame());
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

  async function handleStartExchange() {
    if (exchangeStartedFor.current === game.id) return;
    exchangeStartedFor.current = game.id;
    await handleAction(() => startExchange(game.id));
  }

  async function handleExchange(offerIndex, selectedIndex) {
    await handleAction(() =>
      exchangeIngredient(game.id, offerIndex, selectedIndex)
    );
  }

  async function handleSkipExchange() {
    await handleAction(() => skipExchange(game.id));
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
      ) : game.phase === "exchange" ? (
        <ExchangePage
          game={game}
          loading={loading}
          error={error}
          onStartExchange={handleStartExchange}
          onExchange={handleExchange}
          onSkip={handleSkipExchange}
        />
      ) : game.phase === "cooking" ? (
        <section className="setup-panel cooking-state">
          <div className="section-label">THE NEXT RITUAL</div>
          <h2>Cooking</h2>
          <p className="setup-description">
            The Exchange is complete. Your final ingredients are ready.
          </p>
        </section>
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
