"""Report a complete or interrupted coexistence run without treating missing samples as passes."""
import json
import math
from pathlib import Path
import statistics
import sys


def report(path):
    rows = list(map(json.loads, path.read_text().splitlines()))
    result = {}
    for phase, duration in (("baseline", 120), ("retrieval", 1800)):
        samples = [r for r in rows if r["phase"] == phase]
        values = sorted(r["ms"] for r in samples if r["ms"] is not None)
        if not values:
            return {"complete": False, "missing": phase}
        result[phase] = {
            "complete": [r["t"] for r in samples] == list(range(duration)) and len(values)==duration//5,
            "browser_checks": len(values),
            "median_ms": statistics.median(values),
            "p95_ms": values[math.ceil(0.95 * len(values))-1],
            "min_free_mib": min(r["free"] for r in samples),
            "peak_commit_mib": max(r["commit"] for r in samples)//2**20,
            "mean_cpu": round(statistics.mean(r["cpu"] for r in samples),2),
            "seconds_writing_over_256_pages": sum(r["writes"] > 256 for r in samples),
            "seconds_reading_over_2048_pages": sum(r["reads"] > 2048 for r in samples),
        }
    base, test = result["baseline"], result["retrieval"]
    result["complete"] = base["complete"] and test["complete"]
    result["p95_change_percent"] = round(100*(test["p95_ms"]/base["p95_ms"]-1),2)
    result["latency_pass"] = result["complete"] and test["p95_ms"] <= 1.2 * base["p95_ms"]
    return result


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1])), indent=2))
