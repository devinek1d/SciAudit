# Независимая проверка утверждений по Hagström et al. (CUB)

Для каждой строки прочти утверждение, найди доказательства в статье и запиши собственный вердикт, ID блоков, объяснение и фактическое время в минутах. После этого сравни своё решение с разметкой автора. При расхождении укажи, какие доказательства повлияли на итоговый выбор.

[Статья в PDF](../../output/pdf/cub_paper.pdf) · [Полный текст с ID блоков](../../data/papers/arxiv-2505.16518v3.json)

| ID | Исходное утверждение |
| --- | --- |
| cub_01 | The test split of the DRUID dataset in CUB contains 4,302 samples, of which 43.5% have gold contexts, 56.1% conflicting contexts and only 0.4% irrelevant contexts. |
| cub_02 | Evaluated without context on CUB CounterFact samples, Pythia 6.9B shows the highest memorisation rate (99.6%) among all CUB models, while GPT-2 XL shows the lowest (71.8%). |
| cub_03 | In the Pareto frontier analysis on CounterFact, the LM-CMT pair (Qwen 32B Instruct, Multi-agent) achieves a robustness score of 100.0 with a faithfulness score of 60.32. |
| cub_04 | Instruction tuning correlates with improved performance on conflicting and irrelevant DRUID contexts, with correlations reaching up to rho = 0.77 (PH3 +memory on conflicting DRUID contexts). |
| cub_05 | On CounterFact, Regular (no CMT) model performance across all context types generally decreases as model size increases. |
| cub_06 | The compute budget for all CMT experiments in CUB amounted to about 900 GPU hours in total; API-based experiments cost about 120 USD for Cohere Command A and about 110 USD for OpenAI GPT-4.1/GPT-4.1 mini. |
