# Contribution statement

`devinek1d` selected Alfarra et al. and identified six candidate claims. This part includes the structured paper, the single-pass baseline, the two-call BM25 agent, and the Qwen robustness and second-pass experiments.

The [main report](report.md), [run instructions](../scripts/run_baseline.md), and [raw results](../data/submission/) document the project implementation and experiments. The source checks, proposed corrections, and independent participant sign-off have separate records. [Cross-review worksheet](cross-review.md)

## Second article (CUB, arxiv-2505.16518v3) — qwxlyx

`qwxlyx` selected CUB, prepared its 111 blocks with section and page locations, and formulated `cub_01`–`cub_06`. The author's preliminary verdicts and rationales are saved in `data/review/cub_author_labels.jsonl`.

For the earlier Gemini experiment, `qwxlyx` implemented the one-pass BM25 baseline and two-call agent, prepared the robustness variants, and reviewed raw outputs. The shared Qwen experiment reuses the CUB claims and robustness variants. [Earlier Gemini experiment](cub-report-section.md) · [Shared Qwen results](cub_qwen_metrics.json)

Both participants' reviews, reconciled labels, and available time records are saved in `data/submission/`. Draft corrections to the CUB Qwen outputs await participant confirmation.
