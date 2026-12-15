import { useState } from "react";
import WorkflowTimeline from "../components/WorkflowTimeline";
import { analyzeIncident } from "../services/api";

function Testing({ onRunComplete }) {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");

  const testCases = [
    {
      name: "Brute Force Attack",
      incident: "Repeated failed login attempts from multiple IP addresses",
    },
    {
      name: "Phishing Attack",
      incident: "Employees received suspicious emails requesting password resets",
    },
    {
      name: "Malware Infection",
      incident: "A workstation was infected by malware downloaded from a website",
    },
    {
      name: "DDoS Attack",
      incident: "The company website is experiencing a DDOS attack",
    },
    {
      name: "Ransomware",
      incident: "Ransomware encrypted critical company files",
    },
    {
      name: "SQL Injection",
      incident: "SQL injection attempt detected against customer database",
    },
    {
      name: "Data Exfiltration",
      incident: "Sensitive customer data was copied to an external server",
    },
    {
      name: "Invalid Input",
      incident: "asdfghjkl qwerty zxcvbn",
    },
  ];

  const runTest = async (incident) => {
    try {
      setLoading(true);
      setErrorMsg("");

      const data = await analyzeIncident(incident);
      setResult(data);

      if (onRunComplete) {
        onRunComplete();
      }
    } catch (error) {
      console.error(error);
      setErrorMsg("Test execution failed. Make sure the FastAPI server is running on port 8000.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="testing-page">
      <h2>Security Testing Center</h2>
      <p className="subtitle">
        Execute predefined attack scenarios to validate agent behavior.
      </p>

      <div className="test-grid">
        {testCases.map((test) => (
          <button
            type="button"
            key={test.name}
            className="test-button"
            disabled={loading}
            onClick={() => runTest(test.incident)}
          >
            {test.name}
          </button>
        ))}
      </div>

      {loading && <h3>Running Test...</h3>}
      {errorMsg && <div className="error-banner">{errorMsg}</div>}

      {result && (
        <>
          {result.success === false && (
            <div className="error-banner">
              {result.error || result.message || "Scenario failed validation."}
            </div>
          )}

          <div className="test-results">
            <h2>Test Results</h2>
            <pre>{JSON.stringify(result, null, 2)}</pre>
          </div>

          <WorkflowTimeline workflow={result.workflow} />
        </>
      )}
    </div>
  );
}

export default Testing;
