# Local AI Core

A general-purpose local assistant for a 16 GB Windows mini-PC. The goal is to handle routine reasoning privately while an existing browser automation service keeps running. The first client is job matching. Other clients can use the same local service for documents, planning, coding and multilingual assistance.

**Parked as of 18 December 2026.** The job application trial found no measurable advantage over existing automation. The 4B model hit resource limits. No production integration is planned. See the [final decision and results](DECISION.md), [hardware benchmarks](TRIAL.md) and [offline reproduction guide](OFFLINE.md).

- [16 GB shortlist and exclusions](BMAX.md)
- [Implementation plan, architecture and acceptance tests](PLAN.md)
- [Research catalog and upstream links](REUSE.md)

## First experiment

For the tested BMAX configuration see [the trial guide](TRIAL.md). For a separate new installation, install [Ollama for Windows](https://docs.ollama.com/windows) and Python 3.12 or later (3.12 is the project baseline). Run these commands from the repository root in PowerShell. Pulling a model downloads weights. The test only sends synthetic prompts to localhost and requires no API key.

```powershell
ollama pull qwen3.5:2b
py -3.12 smoke.py qwen3.5:2b --repeats 3
ollama stop qwen3.5:2b
```

The [test](smoke.py) checks English, German, Arabic, missing evidence and a misleading instruction. Each JSON line reports correctness, elapsed time, generation rate if available, and Windows memory snapshots. Exit 0 means every response matched, 1 means a failed case or request, and 2 means the Windows memory reserve was crossed. The script does not unload the model on exit. Check memory during inference as well, since snapshots can miss spikes. Stop the model if the browser slows down.

For comparison, substitute `qwen3.5:0.8b` or, after checking memory, `qwen3.5:4b` in all three commands. Run only one at a time. Never use real private inputs in public tests or issues.

## Design

Applications call the local model service through small task-specific adapters. Deterministic checks validate evidence and permissions before any action. The existing executor owns external actions and records outcomes. Local storage holds approved facts and history. No cloud provider, extra scheduler or second computer is required for the initial test.

This project links to upstream software and does not bundle model weights. No project license has been selected yet.

## Local evidence batches

Use one private SQLite file per client outside the checkout. Trusted host code calls evidence.Memory(path).remember(source, body, expires) with optional Unix expiry, then closes the store. A repeated source replaces the text. Use forget(source) for deletion. The host chooses the database and allowed IDs. Never accept these from model output.

```powershell
'{"task":"search","text":"Berlin"}' | py -3.12 core.py C:\private\example.sqlite --allow handbook
```

The example requires a populated database. Each JSON line returns matching source excerpts, abstention or a blocked status. Treat excerpts as untrusted. Language extraction uses narrow, full-text rules and abstains on unsupported text. No scheduler or external actions are enabled.
