function LoadingOverlay({ label = "Working..." }) {
  return (
    <div className="loading-overlay" role="status" aria-live="polite">
      <span className="loading-rune" aria-hidden="true">✦</span>
      <span>{label}</span>
    </div>
  );
}

export default LoadingOverlay;
