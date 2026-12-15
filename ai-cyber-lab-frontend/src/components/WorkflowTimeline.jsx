function WorkflowTimeline({ workflow }) {

  if (!workflow || workflow.length === 0) {
    return null;
  }

  const getIcon = (agent, output) => {

    if (agent === "Revision Loop") {
      return "🔄";
    }

    if (
      agent === "Verifier" &&
      output?.approved === false
    ) {
      return "❌";
    }

    if (
      agent === "Verifier" &&
      output?.approved === true
    ) {
      return "✅";
    }

    if (agent === "Researcher") {
      return "🔧";
    }

    return "✅";
  };

  return (
    <div className="timeline-container">

      <h2>
        Workflow Timeline
      </h2>

      {workflow.map((step, index) => (

        <div
          key={index}
          className="timeline-step"
        >

          <div className="timeline-icon">
            {getIcon(
              step.agent,
              step.output
            )}
          </div>

          <div className="timeline-content">

            <h4>
              {step.agent}

              {step.iteration &&
                ` (Iteration ${step.iteration})`}
            </h4>

            {step.handoff_from && (
              <p>Handoff from: {step.handoff_from}</p>
            )}

            {step.message && (
              <p>
                {step.message}
              </p>
            )}

            {step.output && (
              <pre>
                {JSON.stringify(
                  step.output,
                  null,
                  2
                )}
              </pre>
            )}

          </div>

        </div>

      ))}

    </div>
  );
}

export default WorkflowTimeline;
