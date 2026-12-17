import IngredientArtwork from "./IngredientArtwork";

function CollectionIngredientCard({
  ingredient,
  onAdd,
  onRemove,
  inPool = false,
  poolFull = false,
  poolCount = 0,
  poolCapacity = 10,
  adding = false,
  poolActionPending = false,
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
      {onAdd && (
        inPool ? (
          <div className="collection-pool-status" role="status">
            已在 Pool
          </div>
        ) : (
          <>
            <button
              type="button"
              className="collection-pool-action collection-add-button"
              onClick={() => onAdd(ingredient)}
              disabled={poolActionPending || poolFull}
            >
              {adding ? "加入中……" : "加入 Pool"}
            </button>
            {poolFull && (
              <p className="collection-pool-full-message" role="status">
                Pool 已滿（{poolCount}/{poolCapacity}），請先移除材料。
              </p>
            )}
          </>
        )
      )}
      {onRemove && (
        <button
          type="button"
          className="collection-remove-button danger-button"
          onClick={() => onRemove(ingredient)}
          disabled={removing || poolActionPending}
        >
          {removing ? "移除中……" : "移出收藏"}
        </button>
      )}
    </article>
  );
}

export default CollectionIngredientCard;
