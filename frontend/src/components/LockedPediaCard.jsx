function LockedPediaCard({ index }) {
  return (
    <article
      className="collection-ingredient-card pedia-locked-card"
      aria-label={`未解鎖圖鑑格位 ${index + 1}`}
    >
      <div className="locked-card-symbol" aria-hidden="true">?</div>
      <div className="locked-card-label">未解鎖</div>
    </article>
  );
}

export default LockedPediaCard;
