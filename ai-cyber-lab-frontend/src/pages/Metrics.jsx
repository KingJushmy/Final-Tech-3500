import { useEffect, useState } from "react";
import MetricsCard from "../components/MetricsCard";
import { getMetrics } from "../services/api";

function Metrics({ refreshTrigger = 0 }) {
  const [metrics, setMetrics] = useState(null);
  const [errorMsg, setErrorMsg] = useState("");

  const fetchMetrics = async () => {
    const data = await getMetrics();
    return data;
  };

  const handleRefresh = async () => {
    try {
      const data = await fetchMetrics();
      setMetrics(data);
      setErrorMsg("");
    } catch (error) {
      console.error(error);
      setErrorMsg("Unable to load metrics from backend.");
    }
  };

  useEffect(() => {
    let active = true;

    getMetrics()
      .then((data) => {
        if (!active) return;
        setMetrics(data);
        setErrorMsg("");
      })
      .catch((error) => {
        if (!active) return;
        console.error(error);
        setErrorMsg("Unable to load metrics from backend.");
      });

    return () => {
      active = false;
    };
  }, [refreshTrigger]);

  if (errorMsg) {
    return (
      <div className="metrics-page">
        <div className="error-banner">{errorMsg}</div>
        <button type="button" className="secondary-button" onClick={handleRefresh}>
          Retry
        </button>
      </div>
    );
  }

  if (!metrics) {
    return <h2>Loading metrics...</h2>;
  }

  const successRate =
    metrics.total_runs > 0
      ? (metrics.successful_runs / metrics.total_runs) * 100
      : 0;

  return (
    <div className="metrics-page">
      <div className="section-header">
        <h2>System Metrics</h2>
        <button type="button" className="secondary-button" onClick={handleRefresh}>
          Refresh
        </button>
      </div>

      <div className="metrics-grid">
        <MetricsCard title="Total Runs" value={metrics.total_runs} />
        <MetricsCard title="Successful Runs" value={metrics.successful_runs} />
        <MetricsCard title="Failed Runs" value={metrics.failed_runs} />
        <MetricsCard title="Avg Iterations" value={metrics.average_iterations} />
        <MetricsCard
          title="Success Rate"
          value={`${successRate.toFixed(1)}%`}
        />
      </div>
    </div>
  );
}

export default Metrics;