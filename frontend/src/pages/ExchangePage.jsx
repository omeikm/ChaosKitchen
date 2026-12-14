import { useEffect, useRef, useState } from "react";
import CustomerRequest from "../components/CustomerRequest";
import SelectedIngredients from "../components/SelectedIngredients";
import LoadingOverlay from "../components/LoadingOverlay";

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
      {loading && <LoadingOverlay label="The exchange is unfolding..." />}

      <aside className="sidebar">
        <CustomerRequest
          request={game.customer_request}
          count={game.required_ingredient_count}
        />
        <SelectedIngredients ingredients={selectedIngredients} />
      </aside>

      <section className="draft-area exchange-area">
        <div className="draft-heading">
          <div className="section-label">THE FINAL CHOICE</div>
          <h2>EXCHANGE RITUAL</h2>
          <p>Choose one offer and one ingredient to replace.</p>
        </div>

        {error && <div className="error-message" role="alert">{error}</div>}

        <div className="exchange-section">
          <div className="exchange-section-heading">
            <span>1</span>
            <div>
              <strong>Choose a new ingredient</strong>
              <small>Select one of the five offers.</small>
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
                  <span className="exchange-card-rune" aria-hidden="true">✦</span>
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
              <strong>Choose an ingredient to replace</strong>
              <small>This material will leave your collection.</small>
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
            {loading ? "EXCHANGING..." : "CONFIRM EXCHANGE"}
          </button>
          <button
            type="button"
            className="skip-button"
            disabled={loading}
            onClick={onSkip}
          >
            SKIP EXCHANGE
          </button>
        </div>
      </section>
    </div>
  );
}

export default ExchangePage;
