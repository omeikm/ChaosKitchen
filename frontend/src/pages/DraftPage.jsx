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
      {loading && <LoadingOverlay label="鍋爐正在攪動……" />}
      <aside className="sidebar">
        <CustomerRequest
          request={game.customer_request}
          count={game.required_ingredient_count}
        />
        <SelectedIngredients ingredients={selectedIngredients} />
      </aside>

      <section className="draft-area">
        <div className="draft-heading">
          <div className="section-label">材料儀式</div>
          <h2>{draftComplete ? "選材完成" : "選擇你的材料"}</h2>
          <p>{draftComplete ? "你的材料庫已準備好進入下一個儀式。" : "只有合適的材料，才能創造完美的混沌。"}</p>
        </div>

        <DraftProgress
          selectedCount={selectedIngredients.length}
          requiredCount={game.required_ingredient_count}
          remaining={game.draft_remaining}
        />

        {error && <div className="error-message" role="alert">{error}</div>}

        {!draftComplete && !currentOffer && (
          <button onClick={onStart} disabled={loading} className="primary-button start-draft">
            {loading ? "準備中……" : "開始選材"}
          </button>
        )}

        {!draftComplete && currentOffer && (
          <>
            <IngredientCard ingredient={currentOffer} />
            <div className="draft-actions">
              <button onClick={onTake} disabled={loading} className="take-button">
                ✦ 拿取
              </button>
              <button onClick={onSkip} disabled={loading} className="skip-button">
                跳過
              </button>
            </div>
          </>
        )}

        {draftComplete && (
          <div className="phase-message">
            <div className="completion-rune" aria-hidden="true">✦</div>
            <h3>選材完成！</h3>
            <p>材料已備妥，準備進入交換階段。</p>
          </div>
        )}
      </section>
    </div>
  );
};

export default DraftPage;