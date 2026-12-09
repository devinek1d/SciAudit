# SciAudit

## Evidence retrieval and verdict accuracy

We compared a single model call with a two-stage evidence agent on scientific claims whose support can be checked in the source article. The local agent found more reference blocks on the Alfarra and ResNet sets, but its verdict agreement fell to zero. On CUB, the Gemini agent tied the baseline on verdict agreement and evidence recall while citing more blocks. This difference is visible only when verdicts and citations are scored separately.

## Data and annotation

| Set | Article | Claims | Reference status |
| --- | --- | ---: | --- |
| Development | Alfarra et al., *Evaluation of Test-Time Adaptation Under Computational Time Constraints*, ICML 2024 | 6 | Preliminary source-based labels |
| Second team article | Hagström et al., *CUB: Benchmarking Context Utilisation Techniques for Language Models*, arXiv v3, 2026 | 6 | Author-recorded labels with a source audit. Peer sign-off pending |
| Held out | He et al., *Deep Residual Learning for Image Recognition*, arXiv v1 | 6 | Preliminary source-based labels |

Claims are linked to full papers represented as blocks with a stable ID, location and text. The Alfarra article contains 459 blocks and CUB contains 111. Source locations and block-level checks for the 12 team claims are listed in the [cross-review worksheet](cross-review.md). All 18 reference verdicts are `warranted`. A constant predictor reaches full verdict agreement on these sets. Evidence recall and precision provide a separate test, and the sample does not support a reliable comparison across verdict classes.

The six Alfarra claims and the CUB author labels are preserved in their original files. The CUB label and correction files use a prediction-shaped format. The supplied human-annotation schema also requires annotator metadata and measured time. The source audit uses its own file so readers can distinguish it from signed peer review and final annotations. [Inputs](../data/submission/inputs.jsonl) · [Source audit](../data/review/source_audit.jsonl)

## Methods

For Alfarra and ResNet, both methods use local Qwen3.5-0.8B Q4_K_M under llama.cpp. The single-pass baseline receives the full structured article. The agent searches the full block index with BM25 and sends up to ten blocks to a first model call. It searches again using the claim and draft rationale, adds up to six unseen blocks and asks the model to verify its draft. The local prompts, model and retrieval settings were fixed before testing on the held-out ResNet article.

For CUB, the baseline and agent both use Gemini `gemini-3-flash-preview`. The CUB baseline sends the top 20 BM25 blocks to one call to stay within the context budget used for the run. The agent uses the two-stage retrieval workflow. This is a separate comparison with a different model and context policy. The results are reported per article.

The verdict metric counts exact agreement with the recorded reference label. Evidence precision is the number of matching claim–block pairs divided by all cited pairs. Evidence recall divides the same numerator by all reference pairs. Both are pooled over the six claims in each article. A correct alternate block can fall outside the reference set, so we also inspect individual examples. [Local runners](../scripts/run_baseline.md) · [CUB runners and logs](cub-report-section.md)

## Experimental results

| Article | Method | Verdict agreement | Evidence precision | Evidence recall |
| --- | --- | ---: | ---: | ---: |
| Alfarra | Baseline | 2/6 | 1/24 | 1/14 |
| Alfarra | Agent | 0/6 | 4/23 | 4/14 |
| CUB | Baseline | 6/6 | 8/10 | 8/10 |
| CUB | Agent | 6/6 | 8/12 | 8/10 |
| ResNet held out | Baseline | 6/6 | 0/24 | 0/10 |
| ResNet held out | Agent | 0/6 | 4/20 | 4/10 |

On ResNet, llama.cpp recorded 194.08 seconds of prompt processing and generation for the baseline and 75.41 seconds across both calls of the agent. These totals include cache effects and exclude human review. Human review time remains unrecorded.

### Second-pass comparison

The saved drafts let us evaluate stopping after the first agent call. On both Alfarra and CUB, verification changed zero verdicts and zero cited block sets out of six. Evidence recall stayed at 4/14 for Alfarra and 8/10 for CUB. The second pass nevertheless supplied a wider candidate set and could revise its explanation. This comparison uses the same saved drafts and requires no new calls.

### Where the methods failed

| Claim | What the article says | What the run did |
| --- | --- | --- |
| `alfarra_01` | Table 2 puts online SHOT at 59.1% mean error and SAR at 63.4%. | The agent found the caption but missed the data block `p05-b001-table`. Both methods returned `contradicted`. This is a retrieval failure. |
| `alfarra_06` | Figure 4 and Section 4.3 put EATA first at all five tested speeds. | The agent cited the relevant blocks `p07-b016` and `p08-b007`, then assigned `contradicted` despite explaining the result correctly. This is a verdict failure. |
| `cub_03` | Table 3 gives the Qwen 32B-I Multi-agent pair 100.0 robustness and 60.32 faithfulness. | The agent retrieved `b043` in the verification stage and omitted it from the final citations. It cited extra blocks and gave the correct verdict. |
| `resnet_03` | Table 2 compares 28.54% with 27.94% top-1 validation error for 34 and 18 plain layers. | The baseline agreed with the verdict but discussed training error. The agent found a relevant paragraph and still assigned `contradicted`. |

The Alfarra worksheet proposes four verdict changes for the baseline and six for the agent, with citation changes in all six responses for each method. The CUB author saved corrections to three evidence sets per method and made zero verdict changes. These records are at different stages of review. [Alfarra proposals](prediction-review.md) · [CUB baseline corrections](../data/submission/llm_corrected_cub.jsonl) · [CUB agent corrections](../data/submission/agent_corrected_cub.jsonl)

## Robustness

The Qwen run uses eight original claims and 16 variants across Alfarra and ResNet. The CUB run uses six original claims and 12 variants for each method. Every claim has one paraphrase and one whitespace-only article variant. The formatting check preserves IDs, text tokens and complete table blocks. Independent confirmation of the paraphrases remains open.

| Run | Variant | Unchanged verdict | Identical citation set | Agreement with reference |
| --- | --- | ---: | ---: | ---: |
| Qwen agent | Paraphrase | 8/8 | 1/8 | 0/8 |
| Qwen agent | Formatting | 8/8 | 5/8 | 0/8 |
| CUB baseline | Paraphrase | 6/6 | 4/6 | 6/6 |
| CUB baseline | Formatting | 6/6 | 5/6 | 6/6 |
| CUB agent | Paraphrase | 6/6 | 5/6 | 6/6 |
| CUB agent | Formatting | 6/6 | 4/6 | 6/6 |

For `alfarra_03`, paraphrasing led the agent to cite the introductory definition it had missed. Its verdict stayed `contradicted`. For `alfarra_05`, formatting replaced a figure-caption citation with a paragraph that explicitly describes fewer adaptation steps. The wrong verdict also persisted. For `cub_03`, the agent's paraphrase dropped the extra citations, leaving the two reference blocks. The inputs have distinct variant IDs, so a change can reflect the identifier as well as wording or whitespace.

A cache bug in the first Qwen robustness run reused original blocks when a formatted article shared their paper ID. We fixed the cache key and reran all eight originals and all 16 variants. Verification now checks the actual retrieved blocks against the article version at the recorded path. [Alfarra and ResNet detail](alfarra-report-section.md) · [CUB detail](cub-report-section.md)

## Reproducibility and review status

The repository includes both runners, the frozen inputs, the saved model outputs and the code that recomputes these tables. It also records the source audit separately from peer review. Independent reviewer decisions, human review times and reconciled `final_annotations.jsonl` are pending. With the current reference sets, the second pass does not improve the observed verdict or exact-citation metrics.

[Code and reproducibility instructions](../README.md) · [Local metrics](evaluation_results.json) · [CUB and stage metrics](team_metrics.json) · [Individual contributions](contributions.md)

### Sources

- Alfarra et al. (2024). *Evaluation of Test-Time Adaptation Under Computational Time Constraints*. [PMLR 235](https://proceedings.mlr.press/v235/alfarra24a.html)
- Hagström et al. (2026). *CUB: Benchmarking Context Utilisation Techniques for Language Models*. [arXiv v3](https://arxiv.org/abs/2505.16518v3)
- He et al. (2015). *Deep Residual Learning for Image Recognition*. [arXiv v1](https://arxiv.org/abs/1512.03385v1)
