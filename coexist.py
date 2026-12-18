"""Bounded Windows coexistence test. Never attaches to existing browsers."""
import ctypes as c
import json
import math
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import psutil
from playwright.sync_api import sync_playwright

OUT = Path("results/coexist-" + time.strftime("%Y%m%d-%H%M%S") + ".jsonl")
pdh = c.WinDLL("pdh")


def check(status):
    if status:
        raise OSError(status)


def counters():
    query = c.c_void_p()
    check(pdh.PdhOpenQueryW(None, 0, c.byref(query)))
    handles = []
    for name in ("Pages Input/sec", "Pages Output/sec", "Committed Bytes"):
        handle = c.c_void_p()
        check(pdh.PdhAddEnglishCounterW(query, "\\Memory\\" + name, 0, c.byref(handle)))
        handles.append(handle)
    check(pdh.PdhCollectQueryData(query))
    while True:
        check(pdh.PdhCollectQueryData(query))
        values = []
        for handle in handles:
            val = (c.c_double * 2)()
            check(pdh.PdhGetFormattedCounterValue(handle, 0x200, None, val))
            values.append(round(val[1]))
        yield values


def probe(page):
    start = time.perf_counter()
    page.set_content('<input id="q"><button onclick="document.title=q.value">Check</button>'
                     + '<div>Sample record</div>' * 300, timeout=2500)
    page.fill("#q", "Berlin", timeout=2500)
    page.click("button", timeout=2500)
    if page.title() != "Berlin":
        raise RuntimeError("readback")
    return round((time.perf_counter() - start) * 1000, 2)


def main():
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    if psutil.virtual_memory().available < 3900 * 2**20:
        raise SystemExit("insufficient starting headroom")
    OUT.parent.mkdir(exist_ok=True)
    print(OUT, flush=True)
    stats = counters()
    next(stats)
    with OUT.open("x") as log, sync_playwright() as pw, ThreadPoolExecutor(1) as pool:
        browser = pw.chromium.launch(channel="msedge", headless=True,
                                     args=["--disable-gpu", "--disable-background-networking"])
        try:
            page = browser.new_page(offline=True)
            for _ in range(4):
                probe(page)
            busy = 0
            for phase, duration in (("baseline", 120), ("retrieval", 1800)):
                if phase == "retrieval":
                    if psutil.virtual_memory().available < 3500 * 2**20:
                        raise SystemExit("insufficient retrieval headroom")
                    from semantic import Encoder
                    encoder = Encoder()
                start = time.monotonic()
                times = []
                for i in range(duration):
                    free = psutil.virtual_memory().available // 2**20
                    cpu = psutil.cpu_percent()
                    reads, writes, commit = next(stats)
                    busy = busy + 1 if cpu > 75 or writes > 256 or reads > 2048 else 0
                    if free < 2800 or busy >= 5:
                        raise SystemExit(f"pressure stop {free=} {cpu=} {reads=} {writes=}")
                    ms = None
                    if i % 5 == 0:
                        if phase == "retrieval":
                            job = pool.submit(encoder.encode, "Where is the station? " * 12, query=True)
                        ms = probe(page)
                        times.append(ms)
                        if phase == "retrieval":
                            job.result(timeout=3)
                    print(json.dumps(dict(phase=phase, t=i, free=free, cpu=cpu, reads=reads,
                                          writes=writes, commit=commit, ms=ms)), file=log, flush=True)
                    time.sleep(max(0, start + i + 1 - time.monotonic()))
                print(phase, len(times), statistics.median(times),
                      sorted(times)[math.ceil(.95 * len(times))-1], flush=True)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
