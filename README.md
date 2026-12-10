# SciAudit

[Описание и инструкции на русском](README-ru.md) · [Отчёт на русском](output/submission/SciAudit-report-ru.pdf) · [Презентация на русском](output/submission/SciAudit-defense-ru.pptx)

This project compares a full-paper, single-pass language-model baseline with an agent that searches for evidence and verifies its initial judgment. The [report](reports/report.md) describes the claims, experiments, results, and limitations. The [contribution statement](reports/contributions.md) records my part of the project.

The course submission files are the [Russian PDF report](output/submission/SciAudit-report-ru.pdf) and [Russian PowerPoint presentation](output/submission/SciAudit-defense-ru.pptx). The comparison covers Alfarra and CUB. The separate held-out evaluation is absent from this submission. The [submission checklist](reports/submission-checklist-ru.md) records the current status and the remaining participant actions.

Start with the [review guide (Russian)](reports/review-guide-ru.md). The canonical [baseline](data/submission/llm_raw.jsonl) and [agent](data/submission/agent_raw.jsonl) each contain 12 unchanged team predictions. The team [robustness inputs](data/robustness/inputs.jsonl) and [saved agent predictions](data/robustness/predictions.jsonl) include Alfarra and CUB only. Historical runs are retained outside the final team dataset.

## Data and runs

| Dataset | Inputs | Predictions and logs |
| --- | --- | --- |
| Alfarra et al., main team article on TTA | [Team inputs; filter alfarra_*](data/submission/inputs.jsonl) | [Baseline](data/submission/llm_raw.jsonl), [agent](data/submission/agent_raw.jsonl), [baseline logs](logs/baseline-local-02/), [agent logs](logs/agent-local-01/) |
| Hagström et al., CUB | [Six CUB claims](data/robustness-cub/original_inputs.jsonl) | [Baseline](data/submission/llm_raw_cub.jsonl), [agent](data/submission/agent_raw_cub.jsonl), [robustness](data/robustness-cub/) |
| Robustness logs, including Alfarra runs | [Original inputs](data/robustness/original_inputs.jsonl), [16 variants](data/robustness/variant_inputs.jsonl), [historical pairing manifest](data/frozen/qwen-2026/robustness-manifest.jsonl), [rerun freeze](data/holdout/freeze.json) | [Original logs](logs/robustness-original-02/), [variant logs](logs/robustness-agent-03/) |

The [source audit and cross-review worksheet](reports/cross-review.md) covers both team articles. The [Alfarra prediction review](reports/prediction-review.md) lists proposed corrections. The reference files used for the experiments are preliminary. Independent review, human times and jointly agreed annotations have yet to be recorded.

## Reproduce the runs

Use Python 3.12 and run from the repository root. Install the validator with `python -m pip install -r requirements.txt`. The archive includes the prepared article JSON. To reconstruct it from the publications, run `python scripts/prepare_alfarra.py output/pdf/alfarra24a.pdf` for Alfarra et al. with PyMuPDF 2.1.

Start the local model using the pinned weights and llama.cpp command in the [run instructions](scripts/run_baseline.md). The following examples use fresh paths so the submitted logs and answers remain available.

```powershell
python run.py --method baseline --input data/frozen/qwen-2026/alfarra_inputs.jsonl --output tmp/replay/alfarra-baseline.jsonl --logs tmp/replay/alfarra-baseline --model qwen3.5-0.8b-q4-k-m --endpoint http://127.0.0.1:8791/v1/chat/completions --constrain-json
python run.py --method agent --input data/frozen/qwen-2026/alfarra_inputs.jsonl --output tmp/replay/alfarra-agent.jsonl --logs tmp/replay/alfarra-agent
python run_agent.py --input data/robustness/original_inputs.jsonl --output tmp/replay/robustness-original.jsonl --logs tmp/replay/robustness-original
python run_agent.py --input data/robustness/variant_inputs.jsonl --output tmp/replay/robustness-variants.jsonl --logs tmp/replay/robustness-variants
```

`python scripts/verify_evaluation.py` checks the saved Qwen runs and recalculates `reports/evaluation_results.json`. `python scripts/verify_team.py` checks the CUB outputs and recomputes `reports/team_metrics.json`, including the comparison of the draft and verification stages. Both verification commands run without an API key. The CUB runners use a Gemini endpoint for new runs and resolve the frozen formatting inputs within the current checkout.

`python scripts/prepare_evaluation.py` reconstructs the local Qwen evaluation inputs and regenerates the freeze manifest. Use a disposable checkout for regeneration. `python scripts/build_submission.py` builds the local review archive and verifies each archived file against the working copy.

The local review copy contains the article text in the JSON and request logs. For public distribution, use the publisher links and preparation scripts where permission to redistribute the full text is absent.
