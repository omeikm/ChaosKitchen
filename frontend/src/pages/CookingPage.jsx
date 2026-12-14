import { useEffect, useRef } from "react";
import CustomerRequest from "../components/CustomerRequest";
import SelectedIngredients from "../components/SelectedIngredients";
import LoadingOverlay from "../components/LoadingOverlay";

function CookingPage({ game, loading, error, onCook, onRetry, onContinue }) {
  const autoCookedGame = useRef(null);
  const cooking = game.phase === "cooking";
  const dish = game.dish;

  useEffect(() => {
    if (
      game.phase === "cooking"
      && !game.dish
      && autoCookedGame.current !== game.id
    ) {
      autoCookedGame.current = game.id;
      onCook();
    }
  }, [game, onCook]);

  return (
    <div className="game-layout cooking-layout">
      {loading && <LoadingOverlay label="The witch is stirring the cauldron..." />}

      <aside className="sidebar">
        <CustomerRequest
          request={game.customer_request}
          count={game.required_ingredient_count}
        />
        <SelectedIngredients ingredients={game.selected_ingredients || []} />
      </aside>

      <section className="draft-area cooking-area">
        <div className="draft-heading">
          <div className="section-label">THE WITCH&apos;S CAULDRON</div>
          <h2>{cooking ? "A new creation is taking shape..." : "The Dish Is Ready"}</h2>
        </div>

        {cooking && !dish && (
          <div className="cooking-cauldron" role="status" aria-live="polite">
            <div className="cauldron-flame" aria-hidden="true">✦</div>
            <div className="cauldron-pot" aria-hidden="true">
              <span className="cauldron-bubble bubble-one" />
              <span className="cauldron-bubble bubble-two" />
              <span className="cauldron-bubble bubble-three" />
            </div>
            <p>The cauldron is weaving your ingredients into something extraordinary.</p>
          </div>
        )}

        {error && (
          <div className="error-message cooking-error" role="alert">
            <p>{error}</p>
            <button
              type="button"
              className="primary-button"
              onClick={onRetry}
              disabled={loading}
            >
              TRY AGAIN
            </button>
          </div>
        )}

        {dish && (
          <article className="dish-result">
            <div className="dish-rune" aria-hidden="true">✧</div>
            <div className="section-label">A CREATION FROM THE CAULDRON</div>
            <h3>{dish.name}</h3>
            <p className="dish-description">{dish.description}</p>
            <div className="cooking-steps">
              <h4>THE RECIPE</h4>
              <ol>
                {dish.cooking_steps.map((step, index) => (
                  <li key={`${index}-${step}`}>{step}</li>
                ))}
              </ol>
            </div>
            <button
              type="button"
              className="primary-button continue-button"
              onClick={onContinue}
              disabled={loading}
            >
              CONTINUE
            </button>
          </article>
        )}
      </section>
    </div>
  );
}

export default CookingPage;
