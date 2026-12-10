# SciAudit

See the [full Russian report](report-ru.md) for the numerical results, the three error analyses, and the original source citations.

The experiment compares one model call with a two-stage agent over 12 claims from Alfarra et al. and CUB. Both runners use Qwen3.5-0.8B Q4_K_M under llama.cpp. The baseline receives the full article. The agent ranks all blocks with BM25 and checks its draft in a second model call. CUB tests transfer of the frozen Qwen pipeline from Alfarra. Earlier CUB experiments used a different Gemini pipeline.

| Article | Method | Verdict agreement | Evidence precision | Evidence recall |
| --- | --- | --- | --- | --- |
| Alfarra | Baseline | 2/6 | 1/24 | 1/14 |
| Alfarra | Agent | 0/6 | 4/23 | 4/14 |
| CUB | Baseline | 6/6 | 3/19 | 3/10 |
| CUB | Agent | 2/6 | 9/23 | 9/10 |

The CUB second pass changed 1 verdicts and 0 evidence sets. The robustness test covers 12 original claims and 24 input variants. Review decisions, measured human review times and final agreed labels remain pending. [CUB metrics and saved predictions](cub_qwen_metrics.json) · [Verification commands](../README-ru.md)
