# Contribution statement

I selected the Alfarra et al. paper and identified candidate claims in the introduction, Figure 1, and the description of the online protocol. I also selected the original ResNet claim passages. The Alfarra part includes the structured full paper, single-pass and BM25 agent runs, the ResNet holdout, and the Qwen robustness tests.

The [main report](report.md), [run instructions](../scripts/run_baseline.md), and [raw results](../data/submission/) document the project implementation and experiments. The source checks, proposed corrections, and independent participant sign-off have separate records. [Cross-review worksheet](cross-review.md)

## Second article (CUB, arxiv-2505.16518v3) — qwxlyx

I selected the CUB paper and extracted its 111 content blocks with section and page locations (`data/papers/arxiv-2505.16518v3.json`, `data/submission/paper_sources.jsonl`). I formulated the six claims `cub_01`–`cub_06`, verified each against the PDF, and produced the manual gold annotations in `data/submission/manual.jsonl` (all six `warranted`).

Because the CUB article text (~123k characters) exceeds the free-tier API context, I implemented the retrieval-based runners used for the second article: `scripts/run_cub_baseline.py` (single-pass baseline over the top-20 BM25 blocks per claim) and `scripts/run_cub_agent.py` (two-stage draft–verify agent over the same BM25 index), plus `scripts/score_cub.py` for the verdict/evidence metrics and `scripts/prepare_cub_robustness.py` for the paraphrase/formatting robustness set in `data/robustness-cub/`. Both runners validate answers against the prediction schema, rotate API keys, and resume after interruption. I ran both systems against a Gemini endpoint, reviewed the raw outputs against the manual annotations, and wrote the corrected files `llm_corrected_cub.jsonl` and `agent_corrected_cub.jsonl`. The CUB section of the report and the manual-verification worksheet ([cub-report-section.md](cub-report-section.md), [cub-manual-verification.md](cub-manual-verification.md)) document the results.

The CUB author labels and PDF source checks are recorded separately. Independent participant decisions and review times are pending.
