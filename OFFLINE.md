# Offline client guide

The host owns the database, allowed sources and job IDs. Use one private directory per client. Keep these files outside Git. SQLite files and checkpoint hashes are unencrypted. Any process with access to the files can read them. Ignore rules are only a safeguard against accidental commits.

## Setup

On the BMAX checkout the environment and verified weights are present. On another Windows x64 machine with Python 3.12 and Edge, run the following once. Package installation and model download require network access. The search process reads local files only.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-trial.txt
.\.venv\Scripts\python.exe fetch_e5.py
```

The [E5 model](https://huggingface.co/intfloat/multilingual-e5-small) is the upstream quantized ONNX variant for AVX512 VNNI. It runs with one inference thread. Each text gets its own query or passage prefix and is pooled over its unpadded tokens. The model truncates at 512 tokens. Do not rely on retrieval for exhaustive checks.

## Run an isolated example

```powershell
$python = '.\.venv\Scripts\python.exe'
$dir = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $dir | Out-Null
$db = Join-Path $dir 'example.sqlite'
$doc = Join-Path $dir 'train.md'
'The last train to Bremen departs from platform seven.' | Set-Content $doc -Encoding utf8
$key = & $python ingest.py $db schedule $doc
'{"task":"semantic_search","text":"Letzte Bahn nach Bremen"}' | & $python core.py $db --allow $key --semantic
'{"task":"required_language","text":"Deutsch ist erforderlich."}' | & $python core.py $db
```

Import reads one explicitly selected UTF-8 .txt or .md file up to 64 KiB. It replaces that document ID atomically and prints the current 768-character chunk IDs. Use one --allow flag per permitted chunk. Keep IDs stable for the same document. Reserve the doc: namespace for imports. An expiry is a Unix timestamp in seconds. Use a fresh database for unrelated clients.

- search uses SQLite FTS5 with all query terms required.
- semantic_search needs --semantic. It returns up to five ranked candidates even for an unrelated query. A hit does not establish a fact. The in-memory index accepts up to 256 excerpts of at most 4096 characters each. Text outside the token limit can be missed.
- required_language accepts a short list of full declarations in English, German and Arabic. Unknown or contradictory clauses trigger abstention. This checks syntax only. A source could itself be false. No model or action follows an abstention.
- All other requests are blocked. Never give a model control of CLI flags, paths, permissions or job IDs.

## Bounded batch recovery

Call checkpoints.resume(memory, allowed, jobs) from the existing client, where jobs contains pairs of opaque IDs and request dictionaries. Consume the iterator. Resubmit the same list after interruption. A 120-second lease covers one attempt. A later call can reclaim an expired lease. Retry delays start at 15 seconds and the limit is three attempts. There is no timer, resident worker or new scheduler.

The checkpoint contains ID, input digest, state, attempts and retry time. It omits original text and outputs. A crash after completion but before consuming an answer can lose that answer. Use a fresh ID for a deliberate new read or after evidence changes. This mechanism is for read-only work only. It cannot guarantee delivery of a result or safely retry a write to an external system.

## Verification

Run the following separately in an idle window. The coexistence test starts a temporary headless Edge instance, runs a two-minute baseline, then encodes one synthetic query every five seconds for 30 minutes. It closes its own browser on exit and writes only timing and system counters. It checks memory each second and exits below 2800 MiB available or after five consecutive high CPU, page input or page output samples. It cannot prevent every transient load spike. Avoid running generation at the same time.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe retrieval_eval.py
.\.venv\Scripts\python.exe coexist.py
.\.venv\Scripts\python.exe coexist_report.py (Get-ChildItem results/coexist-*.jsonl | Sort-Object LastWriteTime | Select-Object -Last 1).FullName
```
