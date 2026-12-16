import { useEffect, useState } from "react";
import CollectionIngredientCard from "../components/CollectionIngredientCard";
import LockedPediaCard from "../components/LockedPediaCard";

function CollectionPage({
  initialTab,
  getPlayerPool,
  removePoolIngredient,
  getPedia,
  onReturn,
}) {
  const [tab, setTab] = useState(initialTab);
  const [pool, setPool] = useState(null);
  const [pedia, setPedia] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const [removingId, setRemovingId] = useState("");

  useEffect(() => {
    let active = true;

    async function loadCollection() {
      try {
        const [poolData, pediaData] = await Promise.all([
          getPlayerPool(),
          getPedia(),
        ]);
        if (active) {
          setPool(poolData);
          setPedia(pediaData);
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "無法載入食材收藏。",
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadCollection();
    return () => {
      active = false;
    };
  }, [getPlayerPool, getPedia]);

  async function handleRemove(ingredient) {
    const confirmed = window.confirm(
      `確定要將「${ingredient.name}」移出目前的食材收藏嗎？此操作不會移除 Pedia 的永久紀錄。`,
    );
    if (!confirmed) return;

    setRemovingId(ingredient.id);
    setError("");
    setFeedback("");
    try {
      const nextPool = await removePoolIngredient(ingredient.id);
      setPool(nextPool);
      setFeedback(`已將「${ingredient.name}」移出食材收藏。`);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "無法移除這項材料。",
      );
    } finally {
      setRemovingId("");
    }
  }

  const pediaEntries = pedia?.entries || [];
  const lockedCount = Math.max(
    0,
    (pedia?.total_count || 0) - pediaEntries.length,
  );

  return (
    <section className="collection-page">
      <div className="collection-heading">
        <div>
          <div className="section-label">魔女的材料圖譜</div>
          <h2>{tab === "pool" ? "食材收藏" : "圖鑑 Pedia"}</h2>
        </div>
        <button
          type="button"
          className="skip-button"
          onClick={onReturn}
        >
          返回遊戲
        </button>
      </div>

      <div className="collection-tabs" role="tablist" aria-label="收藏頁籤">
        <button
          type="button"
          role="tab"
          aria-selected={tab === "pool"}
          className={tab === "pool" ? "active" : ""}
          onClick={() => setTab("pool")}
        >
          食材收藏
          {pool && <span>{pool.count} / {pool.capacity}</span>}
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === "pedia"}
          className={tab === "pedia" ? "active" : ""}
          onClick={() => setTab("pedia")}
        >
          圖鑑 Pedia
          {pedia && (
            <span>
              {pedia.entries.length}
              {pedia.total_count ? ` / ${pedia.total_count}` : ""}
            </span>
          )}
        </button>
      </div>

      {feedback && (
        <div className="collection-feedback" role="status">
          {feedback}
        </div>
      )}
      {error && (
        <div className="error-message" role="alert">
          {error}
        </div>
      )}

      {loading ? (
        <div className="collection-loading" role="status">
          正在翻閱材料圖譜……
        </div>
      ) : tab === "pool" ? (
        pool?.ingredients?.length ? (
          <div className="collection-grid">
            {pool.ingredients.map((ingredient) => (
              <CollectionIngredientCard
                key={ingredient.id}
                ingredient={ingredient}
                onRemove={handleRemove}
                removing={removingId === ingredient.id}
              />
            ))}
          </div>
        ) : (
          <div className="collection-empty">
            <span aria-hidden="true">✦</span>
            <h3>目前沒有已擁有的材料</h3>
            <p>在新遊戲中取得材料後，它們會出現在此處。</p>
          </div>
        )
      ) : pediaEntries.length || lockedCount > 0 ? (
        <div className="collection-grid pedia-grid">
          {pediaEntries.map((entry) => (
            <CollectionIngredientCard
              key={entry.ingredient.id}
              ingredient={entry.ingredient}
            />
          ))}
          {Array.from({ length: lockedCount }, (_, index) => (
            <LockedPediaCard key={`locked-${index}`} index={index} />
          ))}
        </div>
      ) : (
        <div className="collection-empty">
          <span aria-hidden="true">◇</span>
          <h3>圖鑑尚未記錄任何材料</h3>
          <p>完成選材或交換後，新的發現會永久保存在此。</p>
        </div>
      )}
    </section>
  );
}

export default CollectionPage;
