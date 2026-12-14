import CustomerRequest from "../components/CustomerRequest";
import DraftProgress from "../components/DraftProgress";
import IngredientCard from "../components/IngredientCard";
import SelectedIngredients from "../components/SelectedIngredients";
import LoadingOverlay from "../components/LoadingOverlay";

const DraftPage = ({ game, loading, error, onStart, onTake, onSkip }) => {
  const selectedIngredients = game.selected_ingredients || [];
  const currentOffer = game.current_offer?.ingredient ?? null;
  const draftComplete = game.phase !== "draft";

  return (
    <div className="game-layout">
      {loading && <LoadingOverlay label="The cauldron is stirring..." />}
      <aside className="sidebar">
        <CustomerRequest
          request={game.customer_request}
          count={game.required_ingredient_count}
        />
        <SelectedIngredients ingredients={selectedIngredients} />
      </aside>

      <section className="draft-area">
        <div className="draft-heading">
          <div className="section-label">THE INGREDIENT RITUAL</div>
          <h2>{draftComplete ? "Draft Complete" : "Choose Your Ingredients"}</h2>
          <p>{draftComplete ? "Your collection is ready for the next ritual." : "Only the right ingredients can create the perfect chaos."}</p>
        </div>

        <DraftProgress
          selectedCount={selectedIngredients.length}
          requiredCount={game.required_ingredient_count}
          remaining={game.draft_remaining}
        />

        {error && <div className="error-message" role="alert">{error}</div>}

        {!draftComplete && !currentOffer && (
          <button onClick={onStart} disabled={loading} className="primary-button start-draft">
            {loading ? "STARTING..." : "START DRAFT"}
          </button>
        )}

        {!draftComplete && currentOffer && (
          <>
            <IngredientCard ingredient={currentOffer} />
            <div className="draft-actions">
              <button onClick={onTake} disabled={loading} className="take-button">
                ✦ TAKE
              </button>
              <button onClick={onSkip} disabled={loading} className="skip-button">
                SKIP
              </button>
            </div>
          </>
        )}

        {draftComplete && (
          <div className="phase-message">
            <div className="completion-rune" aria-hidden="true">✦</div>
            <h3>Draft Complete!</h3>
            <p>The ingredients are ready for the Exchange phase.</p>
          </div>
        )}
      </section>
    </div>
  );
};

export default DraftPage;