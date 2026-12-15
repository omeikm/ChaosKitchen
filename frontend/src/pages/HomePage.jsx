const HomePage = ({ onStart, loading, error }) => {
  return (
    <section className="setup-panel">
      <div className="section-label">✦ 魔女的契約 ✦</div>
      <h2>踏入廚房</h2>
      <p className="setup-description">
        一位神秘顧客正等待在迷霧彼岸。
        收集合適的材料，為他們烹製一道無愧委託的料理。
      </p>
      {error && <div className="error-message" role="alert">{error}</div>}
      <button
        type="button"
        onClick={onStart}
        disabled={loading}
        className="primary-button"
      >
        {loading ? "召喚中……" : "✦ 開始儀式 ✦"}
      </button>
    </section>
  );
};

export default HomePage;