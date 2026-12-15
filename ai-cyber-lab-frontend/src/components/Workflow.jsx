function Workflow({ workflow }) {
  return (
    <div className="workflow">
      <h2>Agent Workflow</h2>

      {workflow.map((step, index) => (
        <div key={index} className="workflow-card">
          <h3>
            {step.agent}
            {step.iteration ? ` (Iteration ${step.iteration})` : ""}
          </h3>

          {step.message && <p>{step.message}</p>}

          {step.output && (
            <pre>{JSON.stringify(step.output, null, 2)}</pre>
          )}
        </div>
      ))}
    </div>
  );
}

export default Workflow;