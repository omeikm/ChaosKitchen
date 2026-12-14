
import { useRef, useState } from "react";
import {
  createGame,
  startDraft,
  takeOffer,
  skipOffer,
  startExchange,
  exchangeIngredient,
  skipExchange,
  cookGame,
  getGame,
} from "./api/game";
import HomePage from "./pages/HomePage";
import DraftPage from "./pages/DraftPage";
import ExchangePage from "./pages/ExchangePage";
import CookingPage from "./pages/CookingPage";
import GameHeader from "./components/GameHeader";
import "./App.css";

function App() {
  const [game, setGame] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const exchangeStartedFor = useRef(null);
  const cookingStartedFor = useRef(null);
  const [showEvaluationNotice, setShowEvaluationNotice] = useState(false);

  async function handleAction(action) {
    setLoading(true);
    setError("");

    try {
      const result = await action();
      setGame(result);
      return result;
    } catch (err) {
      setError(err instanceof Error ? err.message : "The ritual failed.");
      return null;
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

  async function handleCook() {
    if (cookingStartedFor.current === game.id) return;
    cookingStartedFor.current = game.id;
    const result = await handleAction(() => cookGame(game.id));
    if (!result) {
      cookingStartedFor.current = null;
    }
  }

  async function handleRetryCook() {
    if (loading) return;
    const latestGame = await handleAction(() => getGame(game.id));
    if (!latestGame) {
      cookingStartedFor.current = null;
      return;
    }

    if (latestGame.dish || latestGame.phase !== "cooking") {
      return;
    }

    cookingStartedFor.current = null;
    await handleCook();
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
      ) : game.phase === "evaluation" && showEvaluationNotice ? (
        <section className="setup-panel cooking-state">
          <div className="section-label">THE NEXT RITUAL</div>
          <h2>Evaluation</h2>
          <p className="setup-description">
            Your dish is ready for the customer&apos;s evaluation.
          </p>
        </section>
      ) : game.phase === "cooking" || game.phase === "evaluation" ? (
        <CookingPage
          game={game}
          loading={loading}
          error={error}
          onCook={handleCook}
          onRetry={handleRetryCook}
          onContinue={() => setShowEvaluationNotice(true)}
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
