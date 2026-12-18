"""Summarize synthetic trial logs without exposing local paths or prompts."""
import json
import math
import statistics
from pathlib import Path


def summarize(path):
    *cases, report = map(json.loads, path.read_text(encoding="utf-8-sig").splitlines())
    if "loaded" not in report or not report["loaded"]:
        return
    model = report["loaded"][0]
    if len(cases) != 15 or report["reserve_crossed"] or len(report["reasoning"]) != 6:
        return [path.stem, "incomplete", len(cases), report["min_mib"]]
    warm = cases[1:]
    times = sorted(c["seconds"] for c in warm)
    speeds = [c["tokens_per_second"] for c in warm if c.get("tokens_per_second")]
    return [path.stem, model["digest"][:12], model["size_vram"] // 2**20,
            sum(c["pass"] for c in cases), sum(ok for _, ok in report["reasoning"]),
            round(statistics.median(speeds), 1) if speeds else "-",
            round(report["timings_ms"][0][0]/1000, 2), round(statistics.median(times), 3),
            times[math.ceil(.95 * len(times))-1], report["idle_mib"], report["min_mib"],
            round(report["cpu_mean"], 1), sorted({c["case"] for c in cases if not c["pass"]})]


if __name__ == "__main__":
    for path in sorted(Path("results").glob("*.jsonl")):
        if path.stat().st_size:
            row = summarize(path)
            if row:
                print(" | ".join(map(str, row)))
