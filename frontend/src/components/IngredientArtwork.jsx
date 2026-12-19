import { useState } from "react";

function IngredientArtwork({ imagePath, name, className = "" }) {
  const [failed, setFailed] = useState(false);

  const resolvedImagePath = imagePath
    ? imagePath.startsWith("/assets/dishes/")
      ? `${import.meta.env.VITE_API_BASE_URL}${imagePath}`
      : `${import.meta.env.BASE_URL}${imagePath.replace(/^\//, "")}`
    : null;

  if (!resolvedImagePath || failed) {
    return (
      <div
        className={`ingredient-artwork ingredient-artwork-fallback ${className}`}
        role="img"
        aria-label={`${name}的圖片暫時無法顯示`}
      >
        <span aria-hidden="true">✦</span>
        <small>圖片尚未備妥</small>
      </div>
    );
  }

  return (
    <div className={`ingredient-artwork ${className}`}>
      <img
        src={resolvedImagePath}
        alt={name}
        loading="lazy"
        onError={() => setFailed(true)}
      />
    </div>
  );
}

export default IngredientArtwork;
