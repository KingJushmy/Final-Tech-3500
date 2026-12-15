import json
from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent.parent / "logs" / "workflow.log"


def save_log(data):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write("\n\n===== RUN =====\n")
        file.write(f"Timestamp: {datetime.now()}\n")
        file.write(json.dumps(data, indent=4))