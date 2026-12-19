import IngredientArtwork from "./IngredientArtwork";

const IngredientCard = ({ ingredient }) => {
  if (!ingredient) {
    return (
      <div className="phase-message">
        <h3>目前沒有獲得材料</h3>
        <p>本輪儀式尚未生成可選材料。</p>
      </div>
    );
  }

  return (
    <article className="cauldron-card">
      <IngredientArtwork
        imagePath={ingredient.image_path}
        name={ingredient.name}
        className="draft-ingredient-artwork"
      />
      <div className="card-decoration" aria-hidden="true">✧</div>
      <div className="section-label">神秘材料</div>
      <h3>{ingredient.name}</h3>
      <p>{ingredient.description}</p>
    </article>
  );
};

export default IngredientCard;