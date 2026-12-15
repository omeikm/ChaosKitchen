const CustomerRequest = ({ request, count }) => (
  <section className="side-panel customer-panel">
    <div className="section-label">顧客心願</div>
    <p className="customer-request">{request}</p>
    <div className="required-count">
      <span>所需材料</span>
      <strong>{count}</strong>
    </div>
  </section>
);

export default CustomerRequest;