import { useEffect, useRef } from "react";
import CustomerRequest from "../components/CustomerRequest";
import SelectedIngredients from "../components/SelectedIngredients";
import LoadingOverlay from "../components/LoadingOverlay";

function CookingPage({ game, loading, error, onCook, onRetry }) {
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
      {loading && <LoadingOverlay label="魔女正在攪動鍋爐……" />}

      <aside className="sidebar">
        <CustomerRequest
          request={game.customer_request}
          count={game.required_ingredient_count}
        />
        <SelectedIngredients ingredients={game.selected_ingredients || []} />
      </aside>

      <section className="draft-area cooking-area">
        <div className="draft-heading">
          <div className="section-label">魔女的鍋爐</div>
          <h2>{cooking ? "新的料理正在成形……" : "料理已完成"}</h2>
        </div>

        {cooking && !dish && (
          <div className="cooking-cauldron" role="status" aria-live="polite">
            <div className="cauldron-flame" aria-hidden="true">✦</div>
            <div className="cauldron-pot" aria-hidden="true">
              <span className="cauldron-bubble bubble-one" />
              <span className="cauldron-bubble bubble-two" />
              <span className="cauldron-bubble bubble-three" />
            </div>
            <p>鍋爐正將你的材料編織成獨一無二的奇妙料理。</p>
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
              再試一次
            </button>
          </div>
        )}

        {dish && (
          <article className="dish-result">
            <div className="dish-rune" aria-hidden="true">✧</div>
            <div className="section-label">鍋爐的作品</div>
            <h3>{dish.name}</h3>
            <p className="dish-description">{dish.description}</p>
            <div className="cooking-steps">
              <h4>烹飪步驟</h4>
              <ol>
                {dish.cooking_steps.map((step, index) => (
                  <li key={`${index}-${step}`}>{step}</li>
                ))}
              </ol>
            </div>
          </article>
        )}
      </section>
    </div>
  );
}

export default CookingPage;
