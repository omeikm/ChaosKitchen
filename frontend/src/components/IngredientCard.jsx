const IngredientCard = ({ ingredient }) => {
  if (!ingredient) {
    return (
      <div className="phase-message">
        <h3>No ingredient is offered</h3>
        <p>The current ritual has not produced an ingredient yet.</p>
      </div>
    );
  }

  return (
    <article className="cauldron-card">
      <div className="card-decoration" aria-hidden="true">✧</div>
      <div className="ingredient-symbol" aria-hidden="true">✦</div>
      <div className="section-label">A MYSTERIOUS INGREDIENT</div>
      <h3>{ingredient.name}</h3>
      <p>{ingredient.description}</p>
    </article>
  );
};

export default IngredientCard;