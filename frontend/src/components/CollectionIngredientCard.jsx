import IngredientArtwork from "./IngredientArtwork";

function CollectionIngredientCard({
  ingredient,
  onRemove,
  removing = false,
}) {
  return (
    <article
      className={`collection-ingredient-card${ingredient.is_rare ? " rare" : " common"}`}
      aria-label={`${ingredient.name}${ingredient.is_rare ? "，稀有材料" : "，普通材料"}`}
    >
      <IngredientArtwork
        imagePath={ingredient.image_path}
        name={ingredient.name}
        className="collection-ingredient-artwork"
      />
      <div className="collection-card-content">
        <div className="collection-card-heading">
          <h3>{ingredient.name}</h3>
          <span className="rarity-badge">
            {ingredient.is_rare ? "稀有" : "普通"}
          </span>
        </div>
        <p>{ingredient.description}</p>
      </div>
      {onRemove && (
        <button
          type="button"
          className="collection-remove-button danger-button"
          onClick={() => onRemove(ingredient)}
          disabled={removing}
        >
          {removing ? "移除中……" : "移出收藏"}
        </button>
      )}
    </article>
  );
}

export default CollectionIngredientCard;
