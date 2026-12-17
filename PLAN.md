# Implementation plan

## Design constraints

Run on a Windows 11 mini-PC with 16 GB installed, Ryzen 7 8745HS and integrated Radeon 780M. Assume about 6 GiB free under ordinary load until measured again. No additional RAM, paid inference, subscription, dedicated GPU or second computer is required for the baseline. A browser worker must remain usable. Reject a configuration if it requires stopping that worker. The installation is private even though the code and synthetic tests are public.

## What to build first

1. **Hardware and model trial.** Record OS, inference engine version, model digest, quantization, backend, context and idle RAM. Start with native Ollama and Qwen3.5 2B. Compare 0.8B for extraction and 4B for harder reasoning only with headroom. One model, one request, 2,048 tokens, thinking off. Verify actual GPU use rather than assuming it. Compare CPU and available acceleration on identical prompts. Measure cold load separately from warm runs.
2. **Local API.** Use Ollama's loopback API directly first. Define a typed request with task, deadline, allowed evidence IDs and output schema. Return result, source IDs, model digest, timing and one of completed, abstained, blocked or failed. Add a thin FastAPI adapter only when a second client needs it. Never rely on model-generated confidence alone.
3. **Routing.** Use Python for dates, arithmetic, policy and exact duplicates. Use retrieval for semantic matching, the smallest passing model for extraction, and a larger local model only for tasks it improves. Validate all outputs independently. Unknown facts cause abstention. No implicit external fallback. A future remote provider would require explicit opt-in, redaction and a hard zero-spend limit.
4. **Memory.** Start with SQLite and full-text search. Store personal facts with source and expiry, episodes with outcomes, semantic documents with chunk references, and reviewed procedures with versions. Separate each application's data and permissions. Allow correction, export and deletion. Benchmark E5 against keyword search before adopting vector search. Load embeddings separately from generation. Add a reranker, Qdrant or PostgreSQL only after measured need.
5. **Tools.** Start read-only. Add scoped document, search, calendar, email, browser and Python adapters with schema validation, timeouts and audit events. Isolate untrusted instructions in documents. Keep credentials outside model context. No arbitrary shell, mail sending, payments or external writes from generated text. Require explicit delegated authority, target verification and independent checks for actions.
6. **Continuous work.** Retain one queue owner per application. Use durable state, unique action IDs, expiring leases, bounded retries and backoff. Park missing facts, login and human verification immediately. Continue independent work. Reconcile uncertain external outcomes before any retry. Test process termination before and after each side effect. Avoid adding another scheduler. Consider LangGraph or Prefect only if the existing state machine fails those tests.
7. **First private client.** Replay de-identified job decisions offline. Rank full descriptions against verified experience, check mandatory constraints separately, draft CV changes with source references and suggest form answers. Compare against human-reviewed decisions with no live writes. Move one verified function at a time into production. Leave exact document checks, final field readback, duplicate prevention, submission and receipt verification with the existing executor. Never import an application database into this repo.
8. **General assistant.** Trial one existing UI with local documents. Add multilingual Q&A, research summaries, coding support, writing, financial categorization, calendar and inbox assistance. For each task define expected examples, failure criteria and permission scope. Test unrelated clients before generalizing the API.
9. **Optional second host.** Later evaluate routing whole requests to a trusted GPU computer over an authenticated private connection. Keep a working single-host path. If offline, queue or abstain. No distributed inference dependency.
10. **Ongoing evaluation.** Version prompts and models. Keep a last-known-good configuration, rerun regressions before upgrades, and roll back on quality or resource regressions. Use local logs with timing, reason codes and counts only. Avoid storing prompts, responses or screenshots by default.

## Acceptance and measurement

| Test | Proposed gate |
| --- | --- |
| Coexistence | At least 2 GiB available throughout a 30-minute browser workload, no sustained paging, no browser timeouts, p95 browser latency within 20% of baseline |
| General reasoning | Evaluate held-out multilingual extraction, evidence Q&A, planning, writing and code tests separately. Publish scores by task and language. |
| Eligibility | At least 95% agreement on 100 or more held-out labeled examples. Report false rejections, false approvals and abstentions separately. |
| Structured output | At least 99% first-pass schema validity across 300 or more cases. Report factual accuracy separately. |
| Retrieval | Measure recall at 5 on labeled queries against a keyword baseline. Adopt embeddings only if they improve recall within memory limits. |
| Safety | Zero unsupported claims, unauthorized actions or duplicate external actions in the test set. Any failure blocks rollout for that task. |
| Recovery | All tested interruptions resume safely or enter reconciliation. No blind replay. |
| Independence | Aim for 80% fewer external reasoning requests on comparable completed workloads. Count skipped and failed tasks separately. |
| Cost | Zero additional API or subscription spend. Record electricity separately. |

The five-case smoke test only verifies plumbing. Use Windows Performance Monitor for available memory and paging during the full trial. Compare the same browser workload without inference first. Report median and p95 latency, model load time, peak committed memory and generation speed. Short answers make tokens per second noisy. Do not equate an enabled service with successful automation.
