function AgentCard({
  title,
  data
}) {

  return (
    <div className="agent-card">
      <h3>{title}</h3>

      <pre>
        {JSON.stringify(
          data,
          null,
          2
        )}
      </pre>

    </div>
  );
}

export default AgentCard;