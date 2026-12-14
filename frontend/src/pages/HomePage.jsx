const HomePage = ({ onStart, loading, error }) => {
  return (
    <section className="setup-panel">
      <div className="section-label">✦ THE WITCH&apos;S CONTRACT ✦</div>
      <h2>Enter the Kitchen</h2>
      <p className="setup-description">
        A mysterious customer waits beyond the veil. Gather the ingredients
        needed to brew a dish worthy of their request.
      </p>
      {error && <div className="error-message" role="alert">{error}</div>}
      <button
        type="button"
        onClick={onStart}
        disabled={loading}
        className="primary-button"
      >
        {loading ? "SUMMONING..." : "✦ BEGIN THE RITUAL ✦"}
      </button>
    </section>
  );
};

export default HomePage;