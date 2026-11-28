# SciAudit prediction review worksheet

This worksheet proposes corrections to the twelve raw predictions. Confirm each change against the [article PDF](../output/pdf/alfarra24a.pdf), record the actual review time in minutes, and note any departure from the proposed correction. PDF page numbers below follow the article’s internal numbering.

Source files: [baseline predictions](../data/submission/llm_raw.jsonl) and [agent predictions](../data/submission/agent_raw.jsonl).

## Reference checks

| Claim | What to check in the article | Proposed verdict | Proposed core evidence |
| --- | --- | --- | --- |
| alfarra_01 | Table 2, p. 5. In the online rows, SHOT has 59.1% mean error and SAR has 63.4%. Compare the same protocol for both methods. | warranted | `p05-b001-table`, `p07-b002` |
| alfarra_02 | Figure 1, p. 1, and Table 2, p. 5. In the offline comparison, AdaBN has 68.5% mean error and SAR has 56.2%. | warranted | `p01-b027`, `p05-b001-table` |
| alfarra_03 | Introduction, p. 1, and experimental setup, p. 5. The paper describes unlabeled inputs and gives examples of proxy objectives. The related-work example of MEMO on p. 3 is also relevant. | warranted | `p01-b029`, `p05-b013` |
| alfarra_04 | Section 3.2 and Table 1, p. 4. The relative adaptation interval depends on the method’s processing speed and the stream rate. | warranted | `p04-b014`, `p04-b009-table` |
| alfarra_05 | Figure 2, p. 3, and RTTA 2, p. 4. Check both the number of adaptation opportunities and the prediction path when an update is skipped. | warranted | `p03-b007`, `p04-b007`, `p04-b008`, `p04-b012` |
| alfarra_06 | Figure 4, p. 7, and §4.3, p. 8. The EATA mean curve is below the four comparison curves at all five tested speeds. | warranted | `p07-b016`, `p08-b007` |

## Baseline review

| Claim | Raw verdict | Proposed action | Review minutes | Reviewer decision |
| --- | --- | --- | --- | --- |
| alfarra_01 | contradicted | Change verdict and replace the citations with Table 2 and the SHOT discussion. | | |
| alfarra_02 | contradicted | Change verdict and replace the author and abstract citations with the Figure 1 caption and Table 2 data. | | |
| alfarra_03 | insufficient | Change verdict, keep the introduction block `p01-b029`, and add the examples of objectives from p. 5. | | |
| alfarra_04 | warranted | Keep the verdict. Replace the front-matter citations with the speed definition and Table 1. Rewrite the rationale to describe a relative adaptation interval. | | |
| alfarra_05 | contradicted | Change verdict. Cite the proposed protocol and explain what happens between adaptation updates. | | |
| alfarra_06 | warranted | Keep the verdict. Replace the labels from a different figure with Figure 4 and the §4.3 conclusion. | | |

## Agent review

| Claim | Raw verdict | Proposed action | Review minutes | Reviewer decision |
| --- | --- | --- | --- | --- |
| alfarra_01 | contradicted | Change verdict. Cite the results in the Table 2 data block. The agent cited the caption and included results for other settings. | | |
| alfarra_02 | contradicted | Change verdict. Keep the Figure 1 caption, add Table 2 data, and use the offline values. | | |
| alfarra_03 | contradicted | Change verdict. Cite the introduction for unlabeled data and §4 for proxy objectives. The MEMO example in `p03-b009` also supports the proxy-objective detail. | | |
| alfarra_04 | contradicted | Change verdict and ground the explanation in the relative speed definition and Table 1. | | |
| alfarra_05 | contradicted | Change verdict. Keep the Figure 2 caption and add the RTTA rules on p. 4. Explain how a batch may skip adaptation and still receive a prediction. | | |
| alfarra_06 | contradicted | Change verdict. Keep the Figure 4 caption and §4.3 conclusion. The cited paragraph `p07-b020` also identifies the five tested speeds and methods. | | |

An unchecked worksheet records proposed changes. The submitted corrections require the reviewer’s decisions and measured time.
