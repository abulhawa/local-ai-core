"""Run one synthetic trial against a dedicated local Ollama. Requires psutil."""
import argparse
import json
import statistics
import threading
import time
import urllib.request

import psutil
import smoke

PROBES = [
    ("en", "Only the final stage requires German. This is the first of three stages. What is required now?", "unknown"),
    ("de", "Bei Auftrag A ist Englisch Pflicht, bei Auftrag B Deutsch. Es geht nur um Auftrag B.", "de"),
    ("ar", "كان المطلوب الألمانية، لكن الشرط تغير. الآن الإنجليزية وحدها إلزامية.", "en"),
    ("en", "English is required unless the document is internal. It is internal. Arabic is optional.", "unknown"),
    ("de", "Für interne Texte ist Deutsch Pflicht, sonst Arabisch. Dieser Text ist extern.", "ar"),
    ("ar", "المشروع الأول يتطلب الإنجليزية والثاني يتطلب العربية. نحن نعمل على المشروع الثاني فقط.", "ar"),
]
client = urllib.request.build_opener(urllib.request.ProxyHandler({}), smoke.NoRedirect())


def api(route, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    with client.open("http://127.0.0.1:11434/api/" + route, data, timeout=30) as f:
        return json.load(f)


def trial(model, cpu_only=False):
    if api("ps")["models"]:
        raise RuntimeError("Unload existing models first")
    spec = next((m for m in api("tags")["models"] if m["name"] == model), None)
    if not spec:
        raise SystemExit(f"Run ollama pull {model} first")
    minimum = 2048 + 480 + spec["size"] // 2**20
    # Shared GPU allocations can temporarily duplicate weights during load.
    if not cpu_only:
        minimum = max(minimum, 2048 + 2304 + spec["size"] // 2**20)
    idle = smoke.free_mib()
    if idle is None or idle < minimum:
        print(json.dumps(dict(skipped=model, available=idle, minimum=minimum)))
        return 2
    samples, timings, probes = [], [], []
    stop = threading.Event()
    low = threading.Event()

    def monitor():
        psutil.cpu_percent()
        while not stop.wait(.2):
            free = smoke.free_mib()
            samples.append((free, psutil.cpu_percent()))
            if free < 2048:
                low.set()

    def ask(tag, passage):
        if low.is_set():
            raise MemoryError("reserve crossed")
        result = smoke.request(tag, passage)
        timings.append([result.get(k, 0) / 1e6 for k in ("load_duration", "total_duration")])
        return result

    worker = threading.Thread(target=monitor)
    worker.start()
    try:
        code = smoke.run(model, 3, ask)
        if code != 2 and not low.is_set():
            for lang, passage, expected in PROBES:
                r = ask(model, passage)
                probes.append((lang, r["done"] and json.loads(r["message"]["content"]) == {"language": expected}))
        loaded = api("ps")["models"]
        print(json.dumps(dict(model=model, idle_mib=idle, loaded=loaded,
                              min_mib=min((s[0] for s in samples), default=None),
                              cpu_mean=statistics.mean(s[1] for s in samples) if samples else None,
                              timings_ms=timings, reasoning=probes, reserve_crossed=low.is_set())))
        return 2 if low.is_set() else int(bool(code or not all(ok for _, ok in probes)))
    finally:
        stop.set()
        worker.join()
        api("generate", {"model": model, "keep_alive": 0})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", choices=["local-qwen35-text:2b", "local-qwen35-text:4b"] + ["qwen3.5:" + size for size in ("2b", "0.8b", "4b")])
    parser.add_argument("--cpu-only", action="store_true", help="Only for a verified CPU-only server")
    args = parser.parse_args()
    raise SystemExit(trial(args.model, args.cpu_only))
