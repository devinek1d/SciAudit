# SciAudit baseline

Run from the project root. Install the validation dependency with `python -m pip install -r requirements.txt`.

To inspect the six full-paper requests locally:

```powershell
python run.py --method baseline --input data/submission/inputs.jsonl --output data/submission/llm_raw.jsonl --logs tmp/baseline-inspection --prepare-only
```

The default is the OpenAI Chat Completions endpoint and the pinned `gpt-5.4-mini-2026-03-17` snapshot. Set `OPENAI_API_KEY` or `SCIAUDIT_API_KEY` in the environment before a live run. For another provider, set `SCIAUDIT_MODEL`, `SCIAUDIT_ENDPOINT`, and, if required, `SCIAUDIT_API_KEY`. The model's context window must fit the entire structured paper and its response.

```powershell
python run.py --method baseline --input data/submission/inputs.jsonl --output data/submission/llm_raw.jsonl --logs logs/baseline-01
```

Each attempt uses a new log directory. The request log records exactly what the model receives, with the model set for live runs. The response files preserve the endpoint bodies. The final JSONL is created after all six predictions pass the teacher's schema and block-ID checks. Human corrections belong in a separate file.

## Local baseline

The local configuration uses [Qwen3.5-0.8B Q4_K_M](https://huggingface.co/gguf/Qwen3.5-0.8B-GGUF/tree/main) with [llama.cpp build b12722](https://github.com/ggml-org/llama.cpp/releases/tag/b12722). The weight file SHA-256 is `34c03032b8697e0f2be00a51fc87309cddf284ed03b670ef51b656f0560b291f`. Keep the model server bound to localhost.

```powershell
llama-server.exe -m qwen3.5-0.8b-Q4_K_M.gguf --alias qwen3.5-0.8b-q4-k-m --host 127.0.0.1 --port 8791 -c 65536 -np 1 --reasoning off --temp 0 --seed 42 -n 768
```

```powershell
python run.py --method baseline --input data/submission/inputs.jsonl --output data/submission/llm_raw.jsonl --logs logs/baseline-local-02 --model qwen3.5-0.8b-q4-k-m --endpoint http://127.0.0.1:8791/v1/chat/completions --constrain-json
```

The completed run is stored in `logs/baseline-local-02`. Use new paths for the outputs and logs when reproducing it.

## Multi-step agent

With the same local server and model, run:

```powershell
python run_agent.py --input data/submission/inputs.jsonl --output data/submission/agent_raw.jsonl --logs logs/agent-local-01
```

BM25 ranks the full article and passes up to ten blocks to the draft call. The agent then searches the same article using the claim and draft rationale, fetching up to six additional blocks. A second call verifies the draft against both sets. Search queries, scores, requests, and both raw responses are logged. The output contains the verification response for each claim.
