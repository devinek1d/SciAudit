# Draft section: CUB article (arxiv-2505.16518v3)

Черновик раздела для `reports/report.md`. Метрики baseline/агента заполняются после прогонов (placeholders ниже). Стиль повторяет существующие разделы отчёта.

---

## Selected paper (second article)

Hagström et al. (2026). *CUB: Benchmarking Context Utilisation Techniques for Language Models*. arXiv:2505.16518v3. The study benchmarks techniques that help language models use external context (gold, conflicting, irrelevant) and analyzes how model size, instruction tuning, and context type affect performance. The SciAudit identifier for this article is `arxiv-2505.16518v3`.

## Claim selection

| ID | Claim | Type | Source location |
| --- | --- | --- | --- |
| cub_01 | The test split of the DRUID dataset in CUB contains 4,302 samples, of which 43.5% have gold contexts, 56.1% conflicting contexts and only 0.4% irrelevant contexts. | `dataset_statistics` | Table 1, p. 4 (block b013) |
| cub_02 | Evaluated without context on CUB CounterFact samples, Pythia 6.9B shows the highest memorisation rate (99.6%) among all CUB models, while GPT-2 XL shows the lowest (71.8%). | `numerical_performance` | Table, p. 10 (blocks b079, b080) |
| cub_03 | In the Pareto frontier analysis on CounterFact, the LM-CMT pair (Qwen 32B Instruct, Multi-agent) achieves a robustness score of 100.0 with a faithfulness score of 60.32. | `comparison_best_result` | Pareto frontier subsection (blocks b042, b043) |
| cub_04 | Instruction tuning correlates with improved performance on conflicting and irrelevant DRUID contexts, with correlations reaching up to rho = 0.77 (PH3 +memory on conflicting DRUID contexts). | `robustness_analysis` | Correlation analysis subsection (blocks b047, b048) |
| cub_05 | On CounterFact, Regular (no CMT) model performance across all context types generally decreases as model size increases. | `generalization_claim` | Results analysis (blocks b035, b066) |
| cub_06 | The compute budget for all CMT experiments in CUB amounted to about 900 GPU hours in total; API-based experiments cost about 120 USD for Cohere Command A and about 110 USD for OpenAI GPT-4.1/GPT-4.1 mini. | `efficiency_cost` | Compute/cost statement (block b110) |

All six manual verdicts are `warranted`; each claim restates numbers or findings stated explicitly in the cited blocks.

## Evaluation limitation

As with the first article, all six claims in this set are `warranted`, so a constant `warranted` predictor would score 6/6 on verdict agreement. Evidence retrieval must be evaluated separately.

## Single-pass baseline (CUB)

The CUB article text (~123k characters) exceeds the free-tier API context, so the baseline sends each claim with the top-20 BM25-scored blocks from the article (task rules allow documented retrieval). Retrieval uses the same BM25 scoring as the agent. The model is Gemini via an OpenAI-compatible endpoint; JSON answers are validated against the prediction schema and cited block IDs must exist.

| Metric | Value |
| --- | ---: |
| Verdict agreement | TBD |
| Evidence precision | TBD |
| Evidence recall | TBD |

[Raw predictions](../data/submission/llm_raw_cub.jsonl) · [Logs](../logs/) · [Runner](../scripts/run_cub_baseline.py)

## Multi-step agent (CUB)

The agent indexes all 111 CUB blocks with BM25, retrieves up to ten blocks for a draft, then up to six previously unseen blocks using the claim and draft rationale. A second call verifies the draft against both sets.

| Method | Verdict agreement | Evidence precision | Evidence recall |
| --- | ---: | ---: | ---: |
| Single-pass baseline | TBD | TBD | TBD |
| Multi-step agent | TBD | TBD | TBD |

[Raw predictions](../data/submission/agent_raw_cub.jsonl) · [Runner](../scripts/run_cub_agent.py)

## Robustness (CUB)

The paired test uses the six CUB claims. One variant per claim rewords the claim (paraphrase); the other keeps the wording and uses a copy of the article with different whitespace in prose, headings, and captions. The manifest is `data/robustness-cub/manifest.jsonl` (12 variants). Semantic equivalence of the paraphrases is pending independent confirmation.

| Input | Unchanged verdict | Same evidence set |
| --- | ---: | ---: |
| Original | — | — |
| Claim paraphrase | TBD | TBD |
| Article formatting | TBD | TBD |
