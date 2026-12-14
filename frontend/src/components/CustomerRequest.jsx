const CustomerRequest = ({ request, count }) => (
  <section className="side-panel customer-panel">
    <div className="section-label">CUSTOMER&apos;S WISH</div>
    <p className="customer-request">{request}</p>
    <div className="required-count">
      <span>Ingredients needed</span>
      <strong>{count}</strong>
    </div>
  </section>
);

export default CustomerRequest;