# 16 GB Windows shortlist

A comparable setup must work with 16 GB installed and integrated graphics, without relying on paid services, a second host or a RAM upgrade. The host also runs a browser. These are candidates for the coexistence test in [PLAN.md](PLAN.md), not certified configurations.

| Candidate | Evidence | What to reuse |
| --- | --- | --- |
| [local_LLM_workspace](https://github.com/Chandanrohit/local_LLM_workspace) | Closest published example. Windows 11, Ryzen 7 7735HS, 16 GB, CPU-only Qwen3.5 4B, Ollama and Open WebUI under Docker. The author reports 13–14 GB system RAM in use under inference. | Start from the author's test methodology and model settings. Drop Docker and the web UI in the first trial to preserve browser capacity. Do not assume the same speed. |
| [AnythingLLM Desktop](https://docs.anythingllm.com/installation-desktop/system-requirements) | Vendor recommends 16 GB and eight CPU cores for basic use. Actual memory depends on the model. | First document-chat trial. Connect to one small local model. Avoid concurrent indexing and generation. |
| [GPT4All](https://docs.gpt4all.io/gpt4all_desktop/models.html) | The catalog lists Phi-3 Mini Instruct at 4 GB required RAM. That figure does not include other applications. | Independent lightweight desktop baseline if the first combination is too heavy. Run separately. |

## Screening exclusions

The [8745HS benchmark](https://berdachuk.com/ai/local-llms-benchmark-amd-ryzen-7-8745hs) used 64 GB in two modules. It is not a comparable memory configuration. [Jan](https://docs.jan.ai/desktop/install/windows) lists a 6 GB GPU memory requirement and [LM Studio](https://lmstudio.ai/docs/app/system-requirements) recommends dedicated VRAM on Windows. Do not assume shared graphics memory provides the same performance. Full multi-service stacks are outside the shortlist until a 16 GB run demonstrates enough headroom.

**Decision:** benchmark native Ollama with 2B first. Try 0.8B if memory is tight. Test 4B only after measuring the smaller model with the browser running. If all fail, keep deterministic tools and retrieval local and defer generative work. No automatic hardware purchase or cloud escalation.
