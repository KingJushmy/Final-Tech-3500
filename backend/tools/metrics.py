import json
from pathlib import Path

METRICS_FILE = Path(__file__).resolve().parent.parent / "logs" / "metrics.json"


def _default_metrics():
    return {
        "total_runs": 0,
        "successful_runs": 0,
        "failed_runs": 0,
        "total_iterations": 0,
        "average_iterations": 0,
    }


def initialize_metrics():
    METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not METRICS_FILE.exists():
        save_metrics(_default_metrics())


def load_metrics():
    initialize_metrics()

    with open(METRICS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_metrics(metrics):
    METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(METRICS_FILE, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)


def update_metrics(success, iterations):
    metrics = load_metrics()
    metrics["total_runs"] += 1

    if success:
        metrics["successful_runs"] += 1
    else:
        metrics["failed_runs"] += 1

    metrics["total_iterations"] += iterations
    metrics["average_iterations"] = round(
        metrics["total_iterations"] / metrics["total_runs"],
        2,
    )

    save_metrics(metrics)


def get_metrics():
    return load_metrics()