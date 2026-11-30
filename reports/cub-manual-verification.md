# Сверка ручной разметки CUB с PDF

Для каждого claim: открой PDF на указанной странице, найди цитируемый блок
и проверь, что числа/утверждение в claim точно совпадают с текстом статьи.
Оригинал PDF: cub_paper.pdf в папке проекта (или https://arxiv.org/abs/2505.16518).

## cub_01 — verdict: `warranted`

**Claim:** The test split of the DRUID dataset in CUB contains 4,302 samples, of which 43.5% have gold contexts, 56.1% conflicting contexts and only 0.4% irrelevant contexts.

**Блок b013** (table, ):

> Table 1: Statistics of the datasets that form CUB. 'Conflict.' and 'Irrel.' denote conflicting and irrelevant contexts, respectively. Dataset | Split | #samples | %Gold | %Conflict. | %Irrel. CounterFact | dev | 198 | 33.3 | 33.3 | 33.3 CounterFact | test | 2,499 | 33.3 | 33.3 | 33.3 NQ | dev | 198 | 33.3 | 33.3 | 33.3 NQ | test | 4,945 | 33.4 | 33.1 | 33.4 DRUID | dev | 198 | 33.3 | 33.3 | 33.3 DRUID | test | 4,302 | 43.5 | 56.1 | 0.4

Проверено: ☐

## cub_02 — verdict: `warranted`

**Claim:** Evaluated without context on CUB CounterFact samples, Pythia 6.9B shows the highest memorisation rate (99.6%) among all CUB models, while GPT-2 XL shows the lowest (71.8%).

**Блок b079** (text, ):

> C.1 CounterFact Samples from the CounterFact dataset can be found in Table 18. The relations covered by the dataset arecapital of(80%),country of origin(9%),location of formation(9%),field of work(1%) and country of citizenship(1%). Rate of memorisation of CUB modelsWe evaluate all Regular LMs on the samples from CUB CounterFact without context. The results can be found in Table 19. We observe rates above 70% for all models. As expected, the highest memorisation rate is found for Pythia. The lowest is found for GPT-2 XL, which also can be expected as the model is quite small.

**Блок b080** (table, ):

> Table 19: Accuracy, proxying memorisation rate, on samples from CounterFact without context. Model | Accuracy GPT-2 XL | 71.8 Pythia | 99.6 Qwen 1.5B | 77.0 Qwen 1.5B-I | 83.1 Qwen 7B | 79.7 Qwen 7B-I | 93.6 Qwen 32B | 78.0 Qwen 32B-I | 94.5 Command A | 90.6 GPT-4.1 mini | 89.4 GPT-4.1 | 97.7

Проверено: ☐

## cub_03 — verdict: `warranted`

**Claim:** In the Pareto frontier analysis on CounterFact, the LM-CMT pair (Qwen 32B Instruct, Multi-agent) achieves a robustness score of 100.0 with a faithfulness score of 60.32.

**Блок b042** (table, ):

> Table 3: Results of the Pareto frontier analysis. Faithfulness = Avg(BCU Gold, BCU Conflicting); Robustness = BCU Irrelevant. LM-CMT pairs sorted by faithfulness score. Dataset | (LM, CMT) | Faithfulness | Robustness CounterFact | (Qwen 32B, Prompting) | 100.00 | 80.67 CounterFact | (Pythia, Prompting) | 99.82 | 86.07 CounterFact | (Pythia, Fine-tuning) | 82.53 | 89.44 CounterFact | (Pythia, Regular) | 78.27 | 91.48 CounterFact | (Qwen 1.5B-I, Multi-agent) | 61.64 | 99.88 CounterFact | (Qwen 32B-I, Multi-agent) | 60.32 | 100.0 NQ | (Qwen 32B, Fine-tuning) | 74.22 | 46.28 NQ | (Qwen 32B-I, ACD) | 67.66 | 57.35 NQ | (Qwen 32B, ACD) | 65.88 | 57.59 NQ | (Qwen 7B-I, Multi-agent) | 59.14 | 73.32 …

**Блок b043** (text, ):

> highly sensitive to both dataset characteristics and model capacity. Specifically, prompting with largescale LMs (e.g., Qwen 32B) consistently defines the high faithfulness region of the frontier. Conversely, the Multi-agent approach emerges as the most robust CMT configuration, frequently anchoring the high-robustness end of the spectrum across all evaluated datasets. It is observed, however, that the efficacy of the Multi-agent approach is intrinsically linked to the underlying LM’s reasoning and instruction-following capabilities.

Проверено: ☐

## cub_04 — verdict: `warranted`

**Claim:** Instruction tuning correlates with improved performance on conflicting and irrelevant DRUID contexts, with correlations reaching up to rho = 0.77 (PH3 +memory on conflicting DRUID contexts).

**Блок b047** (table, ):

> Table 4: Spearman's rho between BCU and model features. Correlation values for Regular or with an absolute value above 0.3 are shown. Dataset Context CMT Corr. Model size DRUID Gold Multi-agent0.42 DRUID Gold ACD0.41 NQ Gold PH3 +memory0.37 DRUID Gold Regular0.36 DRUID Gold Prompting0.36 NQ Conflicting PH3 +memory0.33 NQ Gold Regular0.20 NQ Irrelevant Regular0.14 NQ Conflicting Regular0.09 CounterFact Gold Regular0.04 CounterFact Irrelevant Regular 0.02 CounterFact Conflicting Regular -0.01 DRUID Conflicting Regular-0.08 DRUID Irrelevant Regular-0.20 DRUID Irrelevant PH3 +memory-0.33 CounterFact Conflicting Fine-tuning-0.33 DRUID Irrelevant COIECD-0.44 Instruct tuned DRUID Conflicting PH3 +m…

**Блок b048** (text, ):

> Instruction-tuning is beneficial for conflicting and irrelevant DRUID contexts.We note how instruction tuning generally correlates with im- proved performance on conflicting and irrelevant DRUID contexts (ρ∈[0.29,0.77] ). The conflicting DRUID contexts frequently require the LM to abstain (i.e. respond with a ‘None’) when presented with insufficient contexts – instruction-tuned models are likely more adept at this. Conversely, instruction-tuning is clearly detrimental for conflicting CounterFact contexts (ρ≤ −0.36), potentially because this makes the LMs more critical of unreliable information, as opposed to performing pure causal language modelling.

Проверено: ☐

## cub_05 — verdict: `warranted`

**Claim:** On CounterFact, Regular (no CMT) model performance across all context types generally decreases as model size increases.

**Блок b035** (text, ):

> Context utilisation scales with model size – but with surprising exceptions.From Figure 2, we observe that larger Regular LMs generally achieve superior performance across all context types for NQ and DRUID, following expected scaling laws. On NQ, the best performing Regular model is GPT-4.1, and on DRUID it is Command A. Remarkably, our results reveal that applying the right CMT to a smaller LM can achieve context utilisation performance on par with much larger regular LMs – for instance, Fine-tuning applied to Qwen 7B matches the performance of Regular Qwen 32B on NQ. However, CounterFact reveals a striking counter-intuitive pattern: Regular model performance across all contexts generallyd…

**Блок b066** (table, ):

> Table 6: BCU scores on CUB (values x100). Gold/Conflict./Irrel./Tot. per dataset (CounterFact, NQ, DRUID). Extracted from PDF; a few rows have digit-merging artifacts from text extraction - consult the original PDF for exact values. Dataset CounterFact NQ DRUID Model Method Gold Conflict. Irrel. Tot. Gold Conflict. Irrel. Tot. Gold Conflict. Irrel. Tot. GPT-2 XL Regular 100.096.4 81.0 92.5 43.0 37.6 13.7 31.4 80.9 7.3 76.5 39.6 Fine-tuning 100.092.9 82.4 91.8 46.9 42.3 13.9 34.3 72.4 12.6 47.1 38.7 Prompting 100.096.4 81.0 92.5 42.4 36.2 14.2 30.9 83.3 1.9100.037.7 PH3 +context 100.099.4 44.8 81.4 42.3 36.4 14.0 30.9 79.6 11.6 76.5 41.5 PH3 +memory 100.099.5 76.8 92.1 41.4 35.4 13.9 30.2 81.…

Проверено: ☐

## cub_06 — verdict: `warranted`

**Claim:** The compute budget for all CMT experiments in CUB amounted to about 900 GPU hours in total; API-based experiments cost about 120 USD for Cohere Command A and about 110 USD for OpenAI GPT-4.1/GPT-4.1 mini.

**Блок b110** (text, ):

> J Computational Resources GPT2-XL was evaluated using one Nvidia T4 GPU. Pythia, Qwen 1.5B and Qwen 7B using one A40 GPU. Qwen 32B was evaluated using four A40 GPUs. The compute budget for all CMTs was about 14 hours per model for CounterFact, 28 hours per model for NQ and 21 hours per model for DRUID, amounting to a total of about 900 GPU hours. The costs for the experiments with Cohere Command A amounted to a total of about 120 USD. The costs for the experiments with OpenAI’s GPT-4.1 and GPT-4.1 mini amounted to a total of about 110 USD.

Проверено: ☐
