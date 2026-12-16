import workshopBackground from "../assets/workshop-bg.png";

function SharedBackground() {
  return (
    <div
      className="workshop-background"
      style={{ "--workshop-background": `url("${workshopBackground}")` }}
      aria-hidden="true"
    >
      <div className="workshop-vignette" />
      <div className="workshop-mist mist-one" />
      <div className="workshop-mist mist-two" />
      <div className="magic-particles">
        {Array.from({ length: 8 }, (_, index) => (
          <span key={index} className={`magic-particle particle-${index + 1}`} />
        ))}
      </div>
    </div>
  );
}

export default SharedBackground;
