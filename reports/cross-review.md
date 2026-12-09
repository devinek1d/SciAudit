# Cross-review worksheet

The source audit proposes `warranted` for the 12 claims. It records source checks and suggested evidence. Team members record their own decisions and measured time separately. Page numbers are one-based PDF pages.

The assigned review direction is Alfarra owner → CUB and CUB owner → Alfarra. Each reviewer should open the full source, check the exact claim in [the input file](../data/submission/inputs.jsonl), and compare their selected evidence with the author’s. For different evidence or a different verdict, record the reason before agreeing on the final entry.

| Claim | PDF page | Suggested block IDs | Check against the source |
| --- | --- | --- | --- |
| alfarra_01 | 5, 7 | `p05-b001-table`, `p07-b002` | Online SHOT has 59.1% mean error and SAR has 63.4%; compare the realistic rows for both. |
| alfarra_02 | 1, 5 | `p01-b027`, `p05-b001-table` | Offline AdaBN and SAR are 68.5% and 56.2%, respectively. |
| alfarra_03 | 1, 5 | `p01-b029`, `p05-b013` | The introduction describes unlabeled adaptation; SHOT and TENT illustrate proxy objectives. |
| alfarra_04 | 4 | `p04-b014`, `p04-b009-table` | The interval depends on processing rate relative to the stream; the table gives 1, 3 and 12 for AdaBN, TENT and TTAC-NQ. |
| alfarra_05 | 3, 4 | `p03-b007`, `p04-b007`, `p04-b008`, `p04-b012` | The rule separates adaptation steps from prediction between updates. |
| alfarra_06 | 7, 8 | `p07-b016`, `p08-b007` | Figure 4 places EATA below the other four mean curves at each tested speed. |
| cub_01 | 3 | `b013` | Table 1 gives 4,302 DRUID test samples and context shares of 43.5%, 56.1% and 0.4%. |
| cub_02 | 20, 23 | `b079`, `b080` | Section C.1 identifies Pythia and GPT-2 XL as the extremes without context. Table 19 gives 99.6% and 71.8%. |
| cub_03 | 8 | `b042`, `b043` | Table 3 gives 100.0 robustness and 60.32 faithfulness for CounterFact, Qwen 32B-I, Multi-agent. |
| cub_04 | 8, 9 | `b047`, `b048` | Table 4 gives Spearman rho=0.77 for PH3 +memory on conflicting DRUID contexts. Section 6.4 describes both conflicting and irrelevant contexts. |
| cub_05 | 7, 16 | `b035`, `b066` | Section 6.1 states the overall CounterFact trend for Regular models. Table 6 shows exceptions, so the qualifier generally matters. |
| cub_06 | 32 | `b110` | Appendix J reports about 900 GPU hours, USD 120 for Cohere Command A and USD 110 for the two OpenAI models. |

[Alfarra PDF](../output/pdf/alfarra24a.pdf) · [CUB PDF](../output/pdf/cub_paper.pdf) · [Machine-readable source audit](../data/review/source_audit.jsonl)

## Reviewer record

For each claim, record your annotator ID, verdict, evidence IDs, rationale and the actual time in minutes. Indicate whether you agreed with the author's verdict and references after opening the source. Save independent decisions using [the review schema](../schemas/review.schema.json). Save agreed evidence and verdicts using [the final annotation schema](../schemas/student_annotation.schema.json), with both participant IDs. Use one agreed or resolved final record per claim.

The same annotation schema covers the original manual annotations and corrections to baseline and agent predictions. Keep model time separate. Record the time for the specific human task from a clock or timer. The [Alfarra prediction review](prediction-review.md) and [CUB correction notes](cub-llm-review-notes.md) link the original and proposed evidence. The time for a later confirmation describes that confirmation, even when an earlier annotation was untimed.

The paraphrases are listed in [the Qwen robustness inputs](../data/robustness/variant_inputs.jsonl) and [the CUB robustness inputs](../data/robustness-cub/variant_inputs.jsonl). Confirm that each keeps the same dataset, comparison, metric, quantities and scope before marking it independently checked.
