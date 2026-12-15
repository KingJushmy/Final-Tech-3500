import { useState } from "react";

import AgentCard from "../components/AgentCard";
import LogViewer from "../components/LogViewer";
import Workflow from "../components/Workflow";
import WorkflowTimeline from "../components/WorkflowTimeline";
import { analyzeIncident } from "../services/api";
import Metrics from "./Metrics";
import Testing from "./Testing";

function Dashboard() {
  const [activeTab, setActiveTab] = useState("analyzer");
  const [incident, setIncident] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState("");
  const [metricsRefreshKey, setMetricsRefreshKey] = useState(0);

  const handleRunComplete = () => {
    setMetricsRefreshKey((prev) => prev + 1);
  };

  const submitIncident = async () => {
    if (!incident.trim()) {
      setErrorMsg("Enter an incident description first.");
      return;
    }

    setLoading(true);
    setErrorMsg("");

    try {
      const data = await analyzeIncident(incident);
      setResult(data);
      handleRunComplete();
    } catch (error) {
      console.error(error);
      setErrorMsg("Backend connection failed. Make sure the FastAPI server is running on port 8000.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dashboard">
      <h1>AI Cybersecurity Incident Response Lab</h1>
      <p className="subtitle">Multi-Agent Security Analysis Platform</p>

      <div className="nav-tabs" role="tablist">
        <button
          type="button"
          className={`nav-tab ${activeTab === "analyzer" ? "active" : ""}`}
          onClick={() => setActiveTab("analyzer")}
        >
          Incident Analyzer
        </button>
        <button
          type="button"
          className={`nav-tab ${activeTab === "testing" ? "active" : ""}`}
          onClick={() => setActiveTab("testing")}
        >
          Testing Center
        </button>
        <button
          type="button"
          className={`nav-tab ${activeTab === "metrics" ? "active" : ""}`}
          onClick={() => setActiveTab("metrics")}
        >
          System Metrics
        </button>
      </div>

      {activeTab === "analyzer" && (
        <div>
          <textarea
            rows="6"
            value={incident}
            placeholder="Describe a cybersecurity incident..."
            onChange={(e) => setIncident(e.target.value)}
          />

          <button
            type="button"
            className="primary-button"
            disabled={loading}
            onClick={submitIncident}
          >
            {loading ? "Analyzing..." : "Analyze Incident"}
          </button>

          {errorMsg && <div className="error-banner">{errorMsg}</div>}

          {result && result.success === false && (
            <div className="error-banner">
              {result.error || result.message || "Incident analysis did not complete."}
            </div>
          )}

          {result?.analysis && (
            <AgentCard title="Analyzer Agent" data={result.analysis} />
          )}

          {result?.research && (
            <AgentCard title="Research Agent" data={result.research} />
          )}

          {result?.plan && (
            <AgentCard title="Planner Agent" data={result.plan} />
          )}

          {result?.verification && (
            <AgentCard title="Verifier Agent" data={result.verification} />
          )}

          {result?.workflow && (
            <>
              <WorkflowTimeline workflow={result.workflow} />
              <Workflow workflow={result.workflow} />
            </>
          )}

          <LogViewer result={result} />
        </div>
      )}

      {activeTab === "testing" && (
        <Testing onRunComplete={handleRunComplete} />
      )}

      {activeTab === "metrics" && (
        <Metrics refreshTrigger={metricsRefreshKey} />
      )}
    </div>
  );
}

export default Dashboard;