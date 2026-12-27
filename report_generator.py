import json
import os
from datetime import datetime


def generate_report(results):
    os.makedirs("reports", exist_ok=True)

    report = {
        "project": "Linux Security Auditor",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_checks": len(results),
        "results": results
    }

    filename = datetime.now().strftime(
        "security_report_%Y%m%d_%H%M%S.json"
    )

    filepath = os.path.join("reports", filename)

    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return filepath