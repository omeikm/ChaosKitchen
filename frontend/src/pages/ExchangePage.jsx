import { useEffect, useRef, useState } from "react";
import CustomerRequest from "../components/CustomerRequest";
import SelectedIngredients from "../components/SelectedIngredients";
import LoadingOverlay from "../components/LoadingOverlay";
import IngredientArtwork from "../components/IngredientArtwork";

function offerIngredient(offer) {
  return offer?.ingredient ?? offer;
}

function ExchangePage({
  game,
  loading,
  error,
  onStartExchange,
  onExchange,
  onSkip,
}) {
  const [offerIndex, setOfferIndex] = useState(null);
  const [selectedIndex, setSelectedIndex] = useState(null);
  const startedGameId = useRef(null);

  useEffect(() => {
    if (
      game.phase === "exchange"
      && (!game.exchange_offers || game.exchange_offers.length === 0)
      && startedGameId.current !== game.id
    ) {
      startedGameId.current = game.id;
      onStartExchange();
    }
  }, [game, onStartExchange]);

  const offers = game.exchange_offers || [];
  const selectedIngredients = game.selected_ingredients || [];
  const canConfirm =
    offerIndex !== null
    && selectedIndex !== null
    && !loading;

  return (
    <div className="game-layout exchange-layout">
      {loading && <LoadingOverlay label="交換儀式正在展開……" />}

      <aside className="sidebar">
        <CustomerRequest
          request={game.customer_request}
          count={game.required_ingredient_count}
        />
        <SelectedIngredients ingredients={selectedIngredients} />
      </aside>

      <section className="draft-area exchange-area">
        <div className="draft-heading">
          <div className="section-label">最終抉擇</div>
          <h2>交換儀式</h2>
          <p>選擇一道候選材料，再選擇一項要替換的材料。</p>
        </div>

        {error && <div className="error-message" role="alert">{error}</div>}

        <div className="exchange-section">
          <div className="exchange-section-heading">
            <span>1</span>
            <div>
              <strong>選擇新材料</strong>
              <small>從五項候選中選擇一項。</small>
            </div>
          </div>
          <div className="exchange-offers">
            {offers.map((offer, index) => {
              const ingredient = offerIngredient(offer);
              const active = offerIndex === index;
              return (
                <button
                  type="button"
                  key={ingredient?.id || `${ingredient?.name}-${index}`}
                  className={`exchange-card${active ? " active" : ""}`}
                  onClick={() => setOfferIndex(index)}
                  disabled={loading}
                  aria-pressed={active}
                >
                  <IngredientArtwork
                    imagePath={ingredient?.image_path}
                    name={ingredient?.name || "候選材料"}
                    className="exchange-ingredient-artwork"
                  />
                  <strong>{ingredient?.name}</strong>
                  <span>{ingredient?.description}</span>
                </button>
              );
            })}
          </div>
        </div>

        <div className="exchange-section">
          <div className="exchange-section-heading">
            <span>2</span>
            <div>
              <strong>選擇要替換的材料</strong>
              <small>這項材料將離開你的材料庫。</small>
            </div>
          </div>
          <div className="exchange-selected">
            {selectedIngredients.map((offer, index) => {
              const ingredient = offerIngredient(offer);
              const active = selectedIndex === index;
              return (
                <button
                  type="button"
                  key={ingredient?.id || `${ingredient?.name}-${index}`}
                  className={`exchange-selected-card${active ? " active" : ""}`}
                  onClick={() => setSelectedIndex(index)}
                  disabled={loading}
                  aria-pressed={active}
                >
                  <IngredientArtwork
                    imagePath={ingredient?.image_path}
                    name={ingredient?.name || "已選材料"}
                    className="exchange-selected-artwork"
                  />
                  <strong>{ingredient?.name}</strong>
                  <span>{ingredient?.description}</span>
                </button>
              );
            })}
          </div>
        </div>

        <div className="draft-actions exchange-actions">
          <button
            type="button"
            className="take-button"
            disabled={!canConfirm}
            onClick={() => onExchange(offerIndex, selectedIndex)}
          >
            {loading ? "交換中……" : "確認交換"}
          </button>
          <button
            type="button"
            className="skip-button danger-button"
            disabled={loading}
            onClick={onSkip}
          >
            放棄交換
          </button>
        </div>
      </section>
    </div>
  );
}

export default ExchangePage;
