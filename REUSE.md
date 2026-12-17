# What to reuse

Research snapshot, 17 December 2026. This is a source review, not a local performance test. Follow upstream links for installation and license terms. Keep integrations behind APIs and review each package and model license before redistribution.

## Scope

Only the [16 GB shortlist](BMAX.md) counts as comparable hardware. The table below is a wider catalog of components and excluded alternatives. It is not a list of systems verified on a 16 GB PC.

## Decision

Try an existing assistant first. Use native Ollama as the common model service and try Open WebUI as an optional front end. Keep the existing automation executor. Only build missing adapters, evidence checks and evaluation cases. If an existing tool meets a requirement, remove the corresponding implementation task.

| Candidate and primary source | What it supplies | Decision for a 16 GB Windows host |
| --- | --- | --- |
| [Ollama](https://docs.ollama.com/windows) | Native model server and [JSON schema output](https://docs.ollama.com/capabilities/structured-outputs) | First trial. One model loaded at a time. |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | GGUF inference, server and hardware backends | Compare if Ollama is slow or GPU offload is unclear. Use the same weights and context. |
| [LocalAI](https://github.com/mudler/LocalAI) | Self-hosted inference, agents and tools | Strong alternative if one service can replace several. Test separately. |
| [Open WebUI](https://github.com/open-webui/open-webui) | Chat interface for local endpoints and retrieval | Optional UI only after the memory gate. Keep branding, disable unreviewed tools and measure idle RAM. |
| [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) | Desktop document chat and workspaces | Try instead of Open WebUI for a document-first workflow. |
| [Jan](https://github.com/janhq/jan) | Desktop chat and local inference | Outside the initial hardware shortlist. Check unattended operation before adoption. |
| [GPT4All](https://github.com/nomic-ai/gpt4all) | Desktop chat and local documents | Alternative for a single user who only wants document Q&A. |
| [Khoj](https://github.com/khoj-ai/khoj) | Personal knowledge, search and scheduled agents | Closest assistant-level alternative. Test offline answers and resource use before adding custom memory. |
| [n8n starter kit](https://github.com/n8n-io/self-hosted-ai-starter-kit) | Workflows, Ollama, Qdrant and PostgreSQL | Reuse workflow patterns. Avoid running the full stack alongside the browser until memory is measured. |
| [Local AI Packaged](https://github.com/coleam00/local-ai-packaged) | Combined local services including n8n, Supabase and chat | Reference deployment for a larger host. Too many services for the initial experiment. |
| [Dify](https://github.com/langgenius/dify) | Visual AI workflows and retrieval | Evaluate if visual authoring becomes necessary. Check license before distribution. |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Stateful workflows and recovery | Add only if the existing queue cannot express branching or resume. |
| [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) | Agent orchestration with local provider examples | Alternative to LangGraph. Do not maintain two orchestrators. |
| [OpenClaw](https://github.com/openclaw/openclaw) | Personal assistant with tools and messaging | Evaluate in isolation with synthetic data. No broad access to mail, credentials or shell. |
| [llama-swap](https://github.com/mostlygeek/llama-swap) | Model switching for inference servers | Only useful if managing multiple standalone servers. |
| [Continue](https://github.com/continuedev/continue) | Coding assistance | Reuse an editor integration for coding instead of building one. |

## Hardware evidence

A [published Ryzen 7 8745HS benchmark](https://berdachuk.com/ai/local-llms-benchmark-amd-ryzen-7-8745hs) tested Qwen3 with ROCm. A [second machine record](https://llm-bench.io/machines/756bc7e9) covers the same APU family. Neither establishes Windows performance for Qwen3.5 with one memory module and an active browser. Check [backend support](https://docs.ollama.com/gpu), inspect actual offload with `ollama ps` during generation and record whether acceleration is active. Shared graphics memory comes from system RAM.

The [Qwen3.5 catalog](https://ollama.com/library/qwen3.5/tags) lists 0.8B, 2B and 4B variants. Download size excludes context cache and runtime overhead. Avoid the unqualified latest tag. Try [multilingual E5 small](https://huggingface.co/intfloat/multilingual-e5-small) for retrieval using its query and passage prefixes. Compare against keyword search and [multilingual MPNet](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) on held-out documents. The [JEPA paper](https://arxiv.org/abs/2610.39302) concerns representation alignment. It does not demonstrate autonomous reasoning or application accuracy.

## Stop building when a trial passes

Test one assistant at a time with the same documents, offline network policy and prompt set. Compare evidence accuracy, memory under browser load, restart behavior, exportability and setup burden. Keep the smallest combination meeting the targets in [PLAN.md](PLAN.md). Record failures as well as successes.
