import { useEffect, useState } from "react";
import { getPlayerId } from "../api/playerId";

function IngredientArtwork({ imagePath, name, className = "" }) {
  const [failedPath, setFailedPath] = useState(null);
  const [dishArtwork, setDishArtwork] = useState(null);

  const resolvedImagePath = imagePath
    ? imagePath.startsWith("/assets/dishes/")
      ? `${import.meta.env.VITE_API_BASE_URL}${imagePath}`
      : `${import.meta.env.BASE_URL}${imagePath.replace(/^\//, "")}`
    : null;
  const isDishImage = imagePath?.startsWith("/assets/dishes/");

  useEffect(() => {
    if (!isDishImage || !resolvedImagePath) {
      return;
    }

    const controller = new AbortController();
    let objectUrl;

    async function loadDishArtwork() {
      try {
        const response = await fetch(resolvedImagePath, {
          headers: {
            "ngrok-skip-browser-warning": "true",
            "X-Player-ID": getPlayerId(),
          },
          signal: controller.signal,
        });

        const contentType = response.headers.get("Content-Type") ?? "";
        if (!response.ok || !contentType.toLowerCase().startsWith("image/")) {
          throw new Error("Dish image response is not a successful image.");
        }

        const blob = await response.blob();
        if (controller.signal.aborted) {
          return;
        }

        objectUrl = URL.createObjectURL(blob);
        setDishArtwork({ path: resolvedImagePath, url: objectUrl });
      } catch {
        if (!controller.signal.aborted) {
          setFailedPath(resolvedImagePath);
        }
      }
    }

    loadDishArtwork();

    return () => {
      controller.abort();
      if (objectUrl) {
        URL.revokeObjectURL(objectUrl);
      }
    };
  }, [isDishImage, resolvedImagePath]);

  const imageSource = isDishImage
    ? dishArtwork?.path === resolvedImagePath
      ? dishArtwork.url
      : null
    : resolvedImagePath;

  if (!resolvedImagePath || failedPath === resolvedImagePath) {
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
      {imageSource && (
        <img
          src={imageSource}
          alt={name}
          loading="lazy"
          onError={() => setFailedPath(resolvedImagePath)}
        />
      )}
    </div>
  );
}

export default IngredientArtwork;
