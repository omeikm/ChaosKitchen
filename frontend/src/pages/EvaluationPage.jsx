import { useEffect, useRef } from "react";
import CustomerRequest from "../components/CustomerRequest";
import SelectedIngredients from "../components/SelectedIngredients";
import LoadingOverlay from "../components/LoadingOverlay";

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
      {loading && <LoadingOverlay label="The customer is considering the dish..." />}

      <aside className="sidebar">
        <CustomerRequest
          request={game.customer_request}
          count={game.required_ingredient_count}
        />
        <SelectedIngredients ingredients={game.selected_ingredients || []} />
      </aside>

      <section className="draft-area evaluation-area">
        <div className="draft-heading">
          <div className="section-label">THE FINAL RITUAL</div>
          <h2>THE CUSTOMER&apos;S VERDICT</h2>
          <p>
            {finished
              ? "The tasting is complete. Here is the customer's verdict."
              : "The customer lifts a spoon and takes a careful first taste..."}
          </p>
        </div>

        <section className="tasting-card">
          <div className="section-label">CUSTOMER TASTING</div>
          <p className="tasting-request">&ldquo;{game.customer_request}&rdquo;</p>
          {dish && <h3>{dish.name}</h3>}
          {!finished && (
            <p className="tasting-status" role="status" aria-live="polite">
              A hush falls over the kitchen as the customer savors the creation.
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
              RETRY EVALUATION
            </button>
          </div>
        )}

        {!finished && !evaluation && (
          <div className="evaluation-pending">
            <span className="tasting-rune" aria-hidden="true">✦</span>
            <strong>The customer is weighing every bite...</strong>
          </div>
        )}

        {evaluation && (
          <article className={`verdict-card${evaluation.satisfied ? " verdict-success" : " verdict-unsatisfied"}`}>
            <div className="verdict-symbol" aria-hidden="true">
              {evaluation.satisfied ? "✦" : "✧"}
            </div>
            <div className="section-label">EVALUATION RESULT</div>
            <h3>{evaluation.satisfied ? "The Customer Is Satisfied" : "The Customer Is Not Satisfied"}</h3>
            <div
              className="score-value"
              role="meter"
              aria-label="Customer score"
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
              <h4>WHY THIS VERDICT</h4>
              <p>{evaluation.reason}</p>
            </section>
            <blockquote className="customer-feedback">
              <span className="section-label">THE CUSTOMER SAYS</span>
              <p>&ldquo;{evaluation.feedback}&rdquo;</p>
            </blockquote>
          </article>
        )}

        {dish && (
          <section className="final-dish-card">
            <div className="section-label">YOUR FINAL DISH</div>
            <h3>{dish.name}</h3>
            <p>{dish.description}</p>
            <h4>COOKING STEPS</h4>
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
            <div className="section-label">GAME FINISHED</div>
            <h3>Your culinary ritual is complete.</h3>
            <button
              type="button"
              className="primary-button new-game-button"
              onClick={onReturnHome}
              disabled={loading}
            >
              RETURN TO MAIN MENU
            </button>
          </section>
        )}
      </section>
    </div>
  );
}

export default EvaluationPage;
