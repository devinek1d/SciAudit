# SciAudit Report

## Selected paper

Alfarra et al. (2024). *Evaluation of Test-Time Adaptation Under Computational Time Constraints*. Proceedings of the 41st International Conference on Machine Learning, PMLR 235, 976–991. [Publication record](https://proceedings.mlr.press/v235/alfarra24a.html)

The study evaluates test-time adaptation methods under an online protocol that accounts for the time each method needs to adapt. The SciAudit identifier for this article is `pmlr-v235-alfarra24a`. Source locations use the PDF's internal page numbering (1–16).

## Claim selection

I selected claims from the article and recorded the source location for each. The repeated comparison of fast and slow methods was consolidated into one claim. The stream-speed result for EATA was added as a separate claim.

| ID | Claim | Type | Source location |
| --- | --- | --- | --- |
| alfarra_01 | In the episodic online ImageNet-C evaluation, the faster SHOT method achieves a lower average error rate than SAR. | `experimental_comparison` | Page 1, Abstract |
| alfarra_02 | In the offline episodic ImageNet-C evaluation, average error is 68.5% for AdaBN and 56.2% for SAR. | `numerical_performance` | Page 1, Figure 1 caption |
| alfarra_03 | Test-time adaptation can use unlabeled test inputs and a proxy objective to adapt a pretrained model at inference time. | `method_definition` | Page 1, Section 1, Introduction |
| alfarra_04 | The computational overhead of test-time adaptation can reduce a method’s processing speed relative to the input stream. | `computational_efficiency` | Pages 1–2, Section 1, Introduction |
| alfarra_05 | Under the proposed online protocol, slower methods adapt on fewer incoming batches, while batches skipped for adaptation still receive predictions. | `protocol_mechanism` | Page 2, Section 1, Introduction |
| alfarra_06 | In the episodic ImageNet-C experiment, EATA has the lowest mean error among the five methods at every tested stream speed. | `experimental_comparison` | Page 8, Section 4.3, Stream Speed Analysis |

The six records are in [inputs.jsonl](../data/submission/inputs.jsonl).

## Evidence review

The table records the evidence blocks, verdicts, and rationales for the six claims above.

| ID | Verdict | Evidence block IDs | Rationale |
| --- | --- | --- | --- |
| alfarra_01 | warranted | `p05-b001-table`, `p07-b002` | Table 2 reports 59.1% for SHOT and 63.4% for SAR online. The offline comparison goes the other way (59.9% versus 56.2%). |
| alfarra_02 | warranted | `p01-b027`, `p05-b001-table` | Figure 1 and Table 2 give those values for the two methods, a difference of 12.3 percentage points. |
| alfarra_03 | warranted | `p01-b029`, `p05-b013` | The introduction describes adaptation from unlabeled inputs. Section 4 gives entropy minimization and mutual-information maximization as examples of proxy objectives. |
| alfarra_04 | warranted | `p04-b014`, `p04-b009-table` | The protocol measures processing speed relative to the stream. Table 1 reports average relative adaptation intervals of 1 for AdaBN, 3 for TENT, and 12 for TTAC-NQ. |
| alfarra_05 | warranted | `p03-b007`, `p04-b007`, `p04-b008`, `p04-b012` | The update occurs at the interval set by relative adaptation speed. Between update steps the available model still predicts. |
| alfarra_06 | warranted | `p07-b016`, `p08-b007` | The EATA curve in Figure 4 is below the other four mean curves at all five speed settings (1/16, 1/8, 1/4, 1/2, and 1). |

## Evaluation limitation

All six claims in the current set have the `warranted` verdict. A system that always predicts this label would score 6/6 on verdict agreement. Evidence retrieval should therefore be evaluated separately, and this set cannot establish how well a system recognizes the other verdict classes.

## Single-pass baseline

The completed baseline uses Qwen3.5-0.8B Q4_K_M locally with llama.cpp build b12722. Each of the six requests contains one claim and the full structured paper. JSON-schema decoding limits each response to four evidence block IDs. The initial attempt was stopped after its first response hit the generation limit while listing evidence IDs.

All six predictions in the completed run passed the submission schema and cited existing block IDs. Against the preliminary verdicts in this report, the model agreed on 2 of 6 claims. It returned two `warranted`, three `contradicted`, and one `insufficient` verdict. These counts measure preliminary verdict agreement. Evidence relevance and human corrections are pending.

[Raw predictions](../data/submission/llm_raw.jsonl) · [Request and response logs](../logs/baseline-local-02/) · [Reproduction instructions](../scripts/run_baseline.md)

## Multi-step agent

The agent used the same local Qwen model and six claims. It indexed all 459 article blocks with BM25, retrieved up to ten blocks for a draft, then retrieved up to six previously unseen blocks using the claim and draft rationale. A second model call checked the draft against both sets. The six saved predictions match the unedited verification responses and passed schema and block-ID validation.

| Method | Verdict agreement | Evidence precision | Evidence recall |
| --- | ---: | ---: | ---: |
| Single-pass baseline | 2/6 (33.3%) | 1/24 (4.2%) | 1/14 (7.1%) |
| Multi-step agent | 0/6 (0.0%) | 4/23 (17.4%) | 4/14 (28.6%) |

Agreement uses the preliminary verdicts above. Evidence precision and recall pool exact claim–block matches across the six claims and use the 14 block references listed above as the reference set. Other relevant blocks may exist. The agent retrieved six of those references as candidates and cited four. It predicted `contradicted` for all six claims, and verification changed none of the draft verdicts. These are exploratory results on one article.

### Error analysis

- **alfarra_01, retrieval.** Both methods missed the Table 2 data block. The agent retrieved its caption, but neither search returned the rows comparing SHOT and SAR. Both methods predicted `contradicted`, although Table 2 shows SHOT at 59.1% and SAR at 63.4% online.
- **alfarra_05, verdict and evidence selection.** The baseline and agent both predicted `contradicted`. The agent cited the Figure 2 caption but omitted the protocol rules describing the separate update and prediction steps. Its rationale applied the assumptions of the current protocol to a claim about the proposed one.
- **alfarra_06, verdict.** The baseline predicted `warranted` but missed both reference blocks. The agent cited both Figure 4 and the authors’ conclusion. Its rationale repeated that EATA had the lowest error across stream speeds and then called the claim contradicted.

[Agent predictions](../data/submission/agent_raw.jsonl) · [Search and model logs](../logs/agent-local-01/) · [Reproduction instructions](../scripts/run_baseline.md)

## Prediction review

The [review worksheet](prediction-review.md) records proposed corrections for all twelve predictions. It preserves the raw outputs and leaves reviewer decisions and measured time open. The exact-ID metrics above use the listed reference IDs. For example, the agent cited a relevant MEMO example for the proxy-objective claim and a paragraph specifying the five stream speeds for the EATA claim. These citations illustrate why exact reference overlap and qualitative relevance should be reported separately.

## Held-out evaluation

I use the six claims I previously selected from *Deep Residual Learning for Image Recognition* as the held-out set. The article was prepared earlier, while the baseline and agent prompts and retrieval settings were developed using the Alfarra et al. article. The held-out run uses the unchanged baseline and agent code and the same Qwen model. The [holdout freeze manifest](../data/holdout/freeze-before-cache-fix.json) records the code, inputs, reference files, model settings, and hashes. [ResNet article](https://arxiv.org/abs/1512.03385v1)

| Method | Verdict agreement | Evidence precision | Evidence recall | Model time |
| --- | ---: | ---: | ---: | ---: |
| Single-pass baseline | 6/6 (100%) | 0/24 (0%) | 0/10 (0%) | 194.08 s |
| Multi-step agent | 0/6 (0%) | 4/20 (20%) | 4/10 (40%) | 75.41 s |

These metrics use the ten preliminary claim–block references. Model time sums prompt processing and generation measured by llama.cpp, including both agent calls. The totals reflect the prompt cache and exclude Python overhead and human review. Review time has yet to be measured.

The held-out result shows why I report verdict and evidence scores separately. The baseline agreed with all six verdicts while missing every exact reference ID. For `resnet_03`, it also discussed training error when the claim concerned validation error. For `resnet_05`, the agent cited the paragraph with the FLOP comparison and then called it contradicted. The three FLOP counts in that paragraph support the claim. All six preliminary labels in this set are `warranted`, which limits what the verdict score can show.

[Held-out baseline answers](../data/holdout/llm_raw.jsonl) · [Held-out agent answers](../data/holdout/agent_raw.jsonl) · [Preliminary references](../data/holdout/preliminary_references.jsonl)

## Robustness

The paired test uses eight existing claims, six from Alfarra et al. and two from ResNet. One variant for each claim changes the wording while keeping the experimental conditions and comparison. The other uses the original wording and a copy of the full article with different whitespace in prose, headings, and captions. The tables retain their exact alignment. An automated check confirms that every block retains its ID, metadata, and text tokens in the formatting variants. The [manifest](../data/robustness/manifest.jsonl) links each variant to its original. Independent confirmation of the paraphrases is pending.

The [first robustness attempt](../logs/robustness-agent-01/) exposed a cache bug. The original and reformatted articles shared a paper ID, so the reformatted inputs retrieved original blocks. The agent now indexes each distinct article version separately. I report the rerun of all eight originals and 16 variants using the corrected version and identical model settings. The [rerun freeze manifest](../data/holdout/freeze.json) records this code revision. The checks compare the retrieved text in each request with the block in its specified article.

A verdict is stable if it stays the same, even when it disagrees with the preliminary reference. Evidence stability requires exactly the same set of cited IDs. Variant identifiers also change, so an observed difference may reflect the identifier as well as wording or whitespace. The reported rerun uses one response per input.

| Input | Verdict agreement with reference | Unchanged verdict | Same evidence set | Evidence recall |
| --- | ---: | ---: | ---: | ---: |
| Original | 0/8 (0%) | — | — | 6/17 (35.3%) |
| Claim paraphrase | 0/8 (0%) | 8/8 (100%) | 1/8 (12.5%) | 5/17 (29.4%) |
| Article formatting | 0/8 (0%) | 8/8 (100%) | 5/8 (62.5%) | 6/17 (35.3%) |

All 24 inputs received `contradicted`. The verdicts therefore stayed consistent while disagreeing with every preliminary reference. Paraphrasing changed the evidence set more often than formatting did on these eight claims. Formatting preserved the aggregate recall, even though it changed the cited set in three cases.

### Paired examples

- **Paraphrase, `alfarra_03`.** The claim says a pretrained model can adapt at inference using unlabeled inputs and a proxy objective. The original answer cited `p03-b009`, `p03-b007`, `p01-b004`, and `p02-b008`, and framed its objection around stream speed. The paraphrase cited the introductory definition `p01-b029` along with `p03-b009` and `p02-b008`. It kept the `contradicted` verdict and shifted its objection to the computational cost of some methods. Section 4 and the introductory definition support the claim. Cost and the use of unlabeled inputs can both be true.
- **Article formatting, `alfarra_05`.** The claim concerns the proposed online protocol, where some batches skip adaptation and still receive predictions. The original answer cited the Figure 2 caption `p03-b007`. The formatting variant replaced that citation with `p04-b012`, which explicitly discusses why slower methods get fewer adaptation steps, and kept the other three citations. Both versions returned `contradicted` while appealing to assumptions of the current protocol. The protocol rule on p. 4 explains how the available model still predicts between updates.

## Conclusion

On both articles, the agent cited more exact reference blocks than the single-pass baseline. Its verdict agreement was lower on both and its second pass preserved the wrong verdict in all six development cases. The robustness test showed that an unchanged verdict can coexist with changing citations and reasoning. These results apply to this model, these two articles, and this small set of claims.

The reference annotations remain preliminary pending independent review. Paraphrase confirmation, final corrections, and measured human review times are still open. The [reproduction guide](../README.md) explains how to rerun the experiments and recalculate the tables. [Machine-readable metrics](evaluation_results.json) · [Contribution statement](contributions.md)
