const DraftProgress = ({ selectedCount, requiredCount, remaining }) => (
  <section className="draft-progress" aria-label="Draft progress">
    <div className="progress-stat">
      <span>INGREDIENTS</span>
      <strong>{selectedCount} / {requiredCount}</strong>
    </div>
    <div className="progress-stat">
      <span>REMAINING OFFERS</span>
      <strong>{remaining} / 10</strong>
    </div>
    <div className="progress-track" aria-hidden="true">
      <div
        className="progress-fill"
        style={{ width: `${Math.max(0, Math.min(100, (remaining / 10) * 100))}%` }}
      />
    </div>
  </section>
);

export default DraftProgress;