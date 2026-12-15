function MetricsCard({
  title,
  value
}) {

  return (
    <div className="metrics-card">

      <h3>{title}</h3>

      <div className="metric-value">
        {value}
      </div>

    </div>
  );
}

export default MetricsCard;