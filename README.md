# SciAudit

This project compares a full-paper, single-pass language-model baseline with an agent that searches for evidence and verifies its initial judgment. The [report](reports/report.md) describes the claims, experiments, results, and limitations. The [contribution statement](reports/contributions.md) records my part of the project.

## Data and runs

| Dataset | Inputs | Predictions and logs |
| --- | --- | --- |
| Alfarra et al., development | [Six claims](data/submission/inputs.jsonl) | [Baseline](data/submission/llm_raw.jsonl), [agent](data/submission/agent_raw.jsonl), [baseline logs](logs/baseline-local-02/), [agent logs](logs/agent-local-01/) |
| He et al., held-out article | [Six ResNet claims](data/holdout/inputs.jsonl), [frozen settings](data/holdout/freeze-before-cache-fix.json) | [Baseline logs](logs/holdout-baseline-01/), [agent logs](logs/holdout-agent-01/) |
| Robustness | [Eight originals](data/robustness/original_inputs.jsonl), [16 variants](data/robustness/variant_inputs.jsonl), [pairing manifest](data/robustness/manifest.jsonl), [rerun freeze](data/holdout/freeze.json) | [Original logs](logs/robustness-original-02/), [variant logs](logs/robustness-agent-03/) |

The [review worksheet](reports/prediction-review.md) lists proposed corrections. The reference files used for the experiments are preliminary. Independent review, human times, and jointly agreed annotations have yet to be recorded.

## Reproduce the runs

Use Python 3.12 and run from the repository root. Install the validator with `python -m pip install -r requirements.txt`. The archive includes the prepared article JSON. To reconstruct it from the publications, see the [ResNet preparation notes](scripts/prepare_resnet.md) and run `python scripts/prepare_alfarra.py output/pdf/alfarra24a.pdf` for Alfarra et al. with PyMuPDF 2.1.

Start the local model using the pinned weights and llama.cpp command in the [run instructions](scripts/run_baseline.md). The following examples use fresh paths so the submitted logs and answers remain available.

```powershell
python run.py --method baseline --input data/holdout/inputs.jsonl --output tmp/replay/holdout-baseline.jsonl --logs tmp/replay/holdout-baseline --model qwen3.5-0.8b-q4-k-m --endpoint http://127.0.0.1:8791/v1/chat/completions --constrain-json
python run_agent.py --input data/holdout/inputs.jsonl --output tmp/replay/holdout-agent.jsonl --logs tmp/replay/holdout-agent
python run_agent.py --input data/robustness/original_inputs.jsonl --output tmp/replay/robustness-original.jsonl --logs tmp/replay/robustness-original
python run_agent.py --input data/robustness/variant_inputs.jsonl --output tmp/replay/robustness-variants.jsonl --logs tmp/replay/robustness-variants
```

`python scripts/prepare_evaluation.py` reconstructs the evaluation inputs from the sources and regenerates the freeze manifest. `python scripts/verify_evaluation.py` checks the saved runs and recalculates the results in `reports/evaluation_results.json`. `python scripts/build_submission.py` builds the local review archive and verifies each archived file against the working copy.

The local review copy contains the article text in the JSON and request logs. For public distribution, use the publisher links and preparation scripts where permission to redistribute the full text is absent.
