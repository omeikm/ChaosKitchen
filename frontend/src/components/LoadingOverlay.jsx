function LoadingOverlay({ label = "處理中……" }) {
  return (
    <div className="loading-overlay" role="status" aria-live="polite">
      <span className="loading-rune" aria-hidden="true">✦</span>
      <span>{label}</span>
    </div>
  );
}

export default LoadingOverlay;
