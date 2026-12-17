import { useEffect, useRef } from "react";
import CustomerRequest from "../components/CustomerRequest";
import SelectedIngredients from "../components/SelectedIngredients";
import LoadingOverlay from "../components/LoadingOverlay";
import IngredientArtwork from "../components/IngredientArtwork";

function EvaluationPage({
  game,
  loading,
  error,
  onEvaluate,
  onRetry,
  onReturnHome,
}) {
  const autoEvaluatedGame = useRef(null);
  const evaluation = game.evaluation;
  const dish = game.dish;
  const finished = game.phase === "finished";

  useEffect(() => {
    if (
      game.phase === "evaluation"
      && !game.evaluation
      && autoEvaluatedGame.current !== game.id
    ) {
      autoEvaluatedGame.current = game.id;
      onEvaluate();
    }
  }, [game, onEvaluate]);

  return (
    <div className="game-layout evaluation-layout">
      {loading && <LoadingOverlay label="顧客正在品味料理……" />}

      <aside className="sidebar">
        <CustomerRequest
          request={game.customer_request}
          count={game.required_ingredient_count}
        />
        <SelectedIngredients ingredients={game.selected_ingredients || []} />
      </aside>

      <section className="draft-area evaluation-area">
        <div className="draft-heading">
          <div className="section-label">最後的儀式</div>
          <h2>顧客的判定</h2>
          <p>
            {finished
              ? "品嚐已結束，以下是顧客的評價。"
              : "顧客舉起湯匙，小心地品嚐了第一口……"}
          </p>
        </div>

        <section className="tasting-card">
          <div className="section-label">顧客品嚐中</div>
          <p className="tasting-request">&ldquo;{game.customer_request}&rdquo;</p>
          {dish && <h3>{dish.name}</h3>}
          {!finished && (
            <p className="tasting-status" role="status" aria-live="polite">
              顧客品味作品時，整間廚房陷入了寂靜。
            </p>
          )}
        </section>

        {error && (
          <div className="error-message evaluation-error" role="alert">
            <p>{error}</p>
            <button
              type="button"
              className="primary-button"
              onClick={onRetry}
              disabled={loading}
            >
              重試評價
            </button>
          </div>
        )}

        {!finished && !evaluation && (
          <div className="evaluation-pending">
            <span className="tasting-rune" aria-hidden="true">✦</span>
            <strong>顧客正在細細品味每一口……</strong>
          </div>
        )}

        {evaluation && (
          <article className={`verdict-card${evaluation.satisfied ? " verdict-success" : " verdict-unsatisfied"}`}>
            <div className="verdict-symbol" aria-hidden="true">
              {evaluation.satisfied ? "✦" : "✧"}
            </div>
            <div className="section-label">評價結果</div>
            <h3>{evaluation.satisfied ? "顧客滿意" : "顧客不滿意"}</h3>
            <div
              className="score-value"
              role="meter"
              aria-label="顧客評分"
              aria-valuemin="0"
              aria-valuemax="100"
              aria-valuenow={evaluation.score}
            >
              <strong>{evaluation.score}</strong>
              <span>/ 100</span>
            </div>
            <div className="score-track" aria-hidden="true">
              <div
                className="score-fill"
                style={{ width: `${Math.max(0, Math.min(100, evaluation.score))}%` }}
              />
            </div>

            <section className="customer-words">
              <h4>評價理由</h4>
              <p>{evaluation.reason}</p>
            </section>
            <blockquote className="customer-feedback">
              <span className="section-label">顧客回饋</span>
              <p>&ldquo;{evaluation.feedback}&rdquo;</p>
            </blockquote>
          </article>
        )}

        {dish && (
          <section className="final-dish-card">
            <div className="section-label">你的最終料理</div>
            <IngredientArtwork
              imagePath={dish.image_path}
              name={dish.name}
              className="final-dish-artwork"
            />
            <h3>{dish.name}</h3>
            <p>{dish.description}</p>
            <h4>烹飪步驟</h4>
            <ol>
              {dish.cooking_steps.map((step, index) => (
                <li key={`${index}-${step}`}>{step}</li>
              ))}
            </ol>
          </section>
        )}

        {finished && evaluation && (
          <section className="game-finished">
            <div className="completion-rune" aria-hidden="true">✦</div>
            <div className="section-label">遊戲結束</div>
            <h3>你的料理儀式已經完成。</h3>
            <button
              type="button"
              className="primary-button new-game-button"
              onClick={onReturnHome}
              disabled={loading}
            >
              返回主選單
            </button>
          </section>
        )}
      </section>
    </div>
  );
}

export default EvaluationPage;
