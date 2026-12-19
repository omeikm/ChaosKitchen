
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
  evaluateGame,
  getPlayerPool,
  addPoolIngredient,
  removePoolIngredient,
  getPedia,
  resetPedia,
} from "./api/game";
import HomePage from "./pages/HomePage";
import DraftPage from "./pages/DraftPage";
import ExchangePage from "./pages/ExchangePage";
import CookingPage from "./pages/CookingPage";
import EvaluationPage from "./pages/EvaluationPage";
import GameHeader from "./components/GameHeader";
import SharedBackground from "./components/SharedBackground";
import CollectionPage from "./pages/CollectionPage";
import "./App.css";

function App() {
  const [game, setGame] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [collectionView, setCollectionView] = useState(null);
  const exchangeStartedFor = useRef(null);
  const cookingStartedFor = useRef(null);
  const evaluationStartedFor = useRef(null);

  async function handleAction(action) {
    setLoading(true);
    setError("");

    try {
      const result = await action();
      setGame(result);
      return result;
    } catch (err) {
      setError(err instanceof Error ? err.message : "儀式失敗了，請再試一次。");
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

  async function handleEvaluate() {
    if (evaluationStartedFor.current === game.id) return;
    evaluationStartedFor.current = game.id;
    const result = await handleAction(() => evaluateGame(game.id));
    if (!result) {
      evaluationStartedFor.current = null;
    }
  }

  async function handleRetryEvaluation() {
    if (loading) return;
    const latestGame = await handleAction(() => getGame(game.id));
    if (!latestGame) {
      evaluationStartedFor.current = null;
      return;
    }

    if (latestGame.evaluation || latestGame.phase === "finished") {
      return;
    }

    if (latestGame.phase !== "evaluation") {
      return;
    }

    evaluationStartedFor.current = null;
    await handleEvaluate();
  }

  function handleReturnHome() {
    setGame(null);
    setError("");
    exchangeStartedFor.current = null;
    cookingStartedFor.current = null;
    evaluationStartedFor.current = null;
  }

  return (
    <main className="app">
      <SharedBackground />
      <GameHeader />

      <nav className="collection-nav" aria-label="食材收藏導覽">
        {collectionView ? (
          <button
            type="button"
            className="collection-nav-button"
            onClick={() => setCollectionView(null)}
          >
            返回遊戲
          </button>
        ) : (
          <button
            type="button"
            className="collection-nav-button"
            onClick={() => setCollectionView("pool")}
          >
            食材收藏
          </button>
        )}
      </nav>

      {collectionView ? (
        <CollectionPage
          initialTab={collectionView === "pedia" ? "pedia" : "pool"}
          getPlayerPool={getPlayerPool}
          addPoolIngredient={addPoolIngredient}
          removePoolIngredient={removePoolIngredient}
          getPedia={getPedia}
          resetPedia={resetPedia}
          onReturn={() => setCollectionView(null)}
        />
      ) : !game ? (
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
        <CookingPage
          game={game}
          loading={loading}
          error={error}
          onCook={handleCook}
          onRetry={handleRetryCook}
        />
      ) : game.phase === "evaluation" || game.phase === "finished" ? (
        <EvaluationPage
          game={game}
          loading={loading}
          error={error}
          onEvaluate={handleEvaluate}
          onRetry={handleRetryEvaluation}
          onReturnHome={handleReturnHome}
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
