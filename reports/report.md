# SciAudit

See the [full Russian report](report-ru.md) for the numerical results, the three error analyses, and the original source citations.

The experiment compares one model call with a two-stage agent over 12 claims from Alfarra et al. and CUB. Both runners use Qwen3.5-0.8B Q4_K_M under llama.cpp. The baseline receives the full article. The agent ranks all blocks with BM25 and checks its draft in a second model call. CUB tests transfer of the frozen Qwen pipeline from Alfarra. Earlier CUB experiments used a different Gemini pipeline.

| Article | Method | Verdict agreement | Evidence precision | Evidence recall |
| --- | --- | --- | --- | --- |
| Alfarra | Baseline | 2/6 | 1/24 | 1/11 |
| Alfarra | Agent | 0/6 | 5/23 | 5/11 |
| CUB | Baseline | 6/6 | 2/19 | 2/10 |
| CUB | Agent | 2/6 | 8/23 | 8/10 |

The CUB second pass changed one verdict and retained all evidence sets. The robustness test covers 12 original claims and 24 input variants. All 12 claims have participant reviews and reconciled labels. Eight paraphrases have been confirmed. The supplied review table accepts all 12 CUB Qwen corrections. On CUB, reviewing the Qwen outputs took 81 minutes for the baseline and 105 minutes for the agent. For Alfarra, the per-method records add up to 39 minutes for the baseline and 40 for the agent. The previously reported combined time was 81 minutes. [CUB metrics and saved predictions](cub_qwen_metrics.json) · [Verification commands](../README-ru.md)
