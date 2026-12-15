const DraftProgress = ({ selectedCount, requiredCount, remaining }) => (
  <section className="draft-progress" aria-label="選材進度">
    <div className="progress-stat">
      <span>已選材料</span>
      <strong>{selectedCount} / {requiredCount}</strong>
    </div>
    <div className="progress-stat">
      <span>剩餘提供次數</span>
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