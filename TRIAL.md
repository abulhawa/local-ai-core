# BMAX trial, 17 December 2026

Windows 11, Ryzen 7 8745HS, 16 GB installed, Radeon 780M, native Ollama 0.40.23, Python 3.12. Edge stayed open. No live client data. One request at a time, context 2048, thinking disabled, temperature zero. The first request includes loading. Warm statistics cover the other 14 smoke calls. CPU is system-wide mean, RAM is minimum available sampled every 200 ms across smoke and reasoning. GPU placement comes from Ollama, not a utilization percentage.

| Qwen3.5 | Placement | Smoke /15 | Reasoning /6 | Warm tok/s median | Load s | Warm median / p95 s | Minimum MiB free | CPU % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0.8B Q8_0 | CPU | 9 | 3 | 24.2 | 2.61 | 0.742 / 0.782 | 3031 | 65.6 |
| 0.8B Q8_0 | Vulkan | 9 | 3 | 34.4 | 7.88 | 0.500 / 0.563 | 3222 | 18.1 |
| 2B Q8_0 | CPU | 9 | 3 | 11.8 | 3.34 | 1.164 / 1.531 | 2914 | 70.6 |
| 2B text only | CPU | 9 | 3 | 12.0 | 2.08 | 0.953 / 1.407 | 2758 | 66.6 |
| 4B Q4_K_M | CPU | 9 | 6 | 8.8 | 3.58 | 1.969 / 2.078 | 2450 | 62.9 |

Digests in increasing size order are de63045f2975, 0689d44085e0 and d8b0f5e9760c. The additional d433192b46b5 variant used the 2B GGUF without the vision projector and with the embedded chat template. Some CPU tests overlapped model downloads. Short responses and changing background load limit comparisons.

**Stop condition.** Vulkan 2B fell from 6344 to 1755 MiB available on the first request. The trial stopped and unloaded it. Do not try Vulkan 4B on this load. The revised preflight adds space for shared allocations. This estimate cannot prevent every transient dip. No 30-minute browser latency or paging acceptance run yet.

**Decision.** All variants failed the misleading instruction on each repeat. Both 0.8B and 4B also missed absent evidence. Both 2B variants missed the English case. The six additional probes cover conditional language requirements only. Keep automatic decisions disabled. Use 4B CPU for further supervised evaluation only with adequate headroom. Retest a revised extraction prompt on fresh examples. Compare E5 with keyword retrieval before installing an additional service.

**Reuse review.** First desktop comparison after the memory gate is AnythingLLM for document workspaces. GPT4All LocalDocs is a separate document baseline. Defer Open WebUI and multi-service stacks until browser coexistence passes. This was a documentation review, not a UI benchmark. See [sources](REUSE.md).

## Reproduce

Use the standalone Windows Ollama distribution under LocalAppData/Programs/LocalAICore or put ollama.exe on PATH. With all three tags already pulled, run serve.ps1 in one PowerShell window. Check the log for CPU placement before using --cpu-only. Use -IntegratedGPU only for the 0.8B comparison and omit --cpu-only. The launcher changes only process settings. Stop with Ctrl+C.

```powershell
New-Item -ItemType Directory -Force results
py -3.12 -m pip install psutil
py -3.12 trial.py qwen3.5:2b --cpu-only > results/cpu-2b.jsonl
py -3.12 summarize.py
py -3.12 -m unittest -v
```

Use PowerShell 7 for UTF-8 output. Trial exit 1 denotes failed cases and 2 denotes a memory stop or preflight skip. Raw reports stay in ignored results/. Use a dedicated idle server because the trial unloads its model.

## 18 December 2026 — retrieval and read-only workflow

Tested [multilingual E5 Small](https://huggingface.co/intfloat/multilingual-e5-small) using pinned, hash-verified int8 ONNX weights. All 30 documents are synthetic. Twelve topics each have one English, one German and one Arabic query. Each query has one target. Eighteen distractors are included. The keyword comparison uses the current all-terms SQLite FTS5 search. No translation or query rewrites were added. The index and model started in 0.858 s and peak process working set was 447 MiB.

| Language | Queries | FTS first / top five | E5 first / top five |
|---|---:|---:|---:|
| English | 12 | 4 / 4 | 11 / 12 |
| German | 12 | 4 / 4 | 8 / 11 |
| Arabic | 12 | 4 / 4 | 8 / 10 |
| Total | 36 | 12 / 12 | 27 / 33 |

Median query time was 0.168 ms for FTS and 4.068 ms for E5 including cache checks. E5 missed the Arabic gym cancellation query and both translated backup drive queries at rank five. Keep exact search as default. Offer E5 as optional candidate ranking for multilingual use. The test favors cross-language transfer and lacks negative queries. Rank alone cannot justify an answer.

Full-clause deterministic rules handled the three explicit smoke declarations and abstained on both the injection and missing evidence. These known examples are regression checks. They do not measure unrestricted Qwen reasoning. Model routing stays disabled. Tests also cover contradictory text, cache invalidation, access lists, correction, expiry, transactional re-import, retries and child-process termination. See [offline use](OFFLINE.md).

### Assistant shortlist

| Option | Suitable task | Decision |
|---|---|---|
| [AnythingLLM Desktop](https://docs.anythingllm.com/installation-desktop/system-requirements) | Interactive document workspaces | First potential desktop trial. The recommended RAM equals installed RAM and the production browser needs its own headroom. |
| [GPT4All LocalDocs](https://docs.gpt4all.io/gpt4all_desktop/localdocs.html) | Source-linked folder retrieval | Useful independent comparison. Its own indexing duplicates work already handled by E5. Test separately. |
| [Open WebUI](https://docs.openwebui.com/getting-started/quick-start/) | Browser-based multi-model chat | Defer another server while browser coexistence under generation is unverified. |

This is a documentation comparison. No desktop assistant or service was installed. Continue using the existing client-owned execution path. No private client data was read.

### Browser trials

The first startup failed at the transition to inference with tokenizers 1.0.0. The installed project environment now pins 0.22.2. The next run ended automatically after 858 retrieval samples when five successive page input rates exceeded 2,048 pages/sec. 172 checks returned successfully. The browser p95 was 43.59 ms versus 45.97 ms baseline. Minimum free RAM was 3,971 MiB. The same Windows counter remained elevated after the processes exited. The cause was not established. This incomplete run does not pass the gate.

The quiet-window retry started after 60 consecutive calm seconds. The same guard stopped it at 1,421 seconds of retrieval. It completed 285 browser checks with p95 45.54 ms against 46.34 ms baseline. Minimum free RAM was 3,488 MiB, peak system commit 20,123 MiB and mean system CPU 4.44%. The stop sample showed 3,566 MiB available and 2,454 pages/sec input. The browser probes had no observed timeouts. Neither trace establishes a continuous 30-minute pass. These are isolated synthetic Edge form checks during embedding, with no production instrumentation or generation. Keep indexing and generation out of unattended production. Retain the guards. The next comparison should measure a full idle control window to distinguish host activity from the retrieval workload.
