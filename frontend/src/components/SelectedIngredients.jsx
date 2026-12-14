function ingredientFromOffer(offer) {
  return offer?.ingredient ?? offer;
}

function SelectedIngredients({ ingredients = [] }) {
  return (
    <section className="side-panel">
      <div className="section-label">YOUR COLLECTION</div>
      {ingredients.length === 0 ? (
        <p className="empty-text">Your cauldron awaits...</p>
      ) : (
        <div className="selected-list">
          {ingredients.map((offer, index) => {
            const ingredient = ingredientFromOffer(offer);
            return (
              <div className="selected-item" key={ingredient?.id || `${ingredient?.name}-${index}`}>
                <span aria-hidden="true">✦</span>
                <div>
                  <strong>{ingredient?.name}</strong>
                  {ingredient?.description && <small>{ingredient.description}</small>}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}

export default SelectedIngredients;
