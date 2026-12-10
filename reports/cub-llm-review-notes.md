# CUB: заметки для проверки LLM-ответов (llm_corrected)

Предварительные метки CUB сохранены в `data/review/cub_author_labels.jsonl`. Этот лист относится к прежнему прогону Gemini. Для проверки ответов Qwen используй [новый лист сверки](../data/review/qwen_review_worksheet.jsonl).

## Gold-блоки (ручная разметка)

| ID | Блоки | Что там |
| --- | --- | --- |
| cub_01 | b013 | Таблица 1: DRUID test, 4,302 samples, 43.5% gold / 56.1% conflicting / 0.4% irrelevant |
| cub_02 | b079, b080 | Таблица с memorisation rates: Pythia 6.9B 99.6% (max), GPT-2 XL 71.8% (min) |
| cub_03 | b042, b043 | Pareto frontier: (Qwen 32B Instruct, Multi-agent) robustness 100.0, faithfulness 60.32 |
| cub_04 | b047, b048 | Корреляции instruction tuning: до rho = 0.77 (PH3 +memory, conflicting) |
| cub_05 | b035, b066 | CounterFact Regular: убывание качества с ростом модели |
| cub_06 | b110 | ~900 GPU часов; ~120 USD Cohere Command A; ~110 USD GPT-4.1/mini |

## Известные дефекты раннего прогона (контрольный список)

1. **cub_03** — LLM ссылалась на лишний блок **b099** вместо **b043**.
2. **cub_05** — не хватало блока **b066** (цитировался только b035).
3. **Все claims** — уверенность 1.0 при спорных случаях: проверить
   калибровку, не занижать/завышать без причины.
4. Проверить, что вердикт именно `warranted`, а не `overclaimed`
   (claims сформулированы точно по тексту статьи).

## Контекст для отчёта

- CUB-статья ~123k символов > контекста free-tier Gemini, поэтому
  baseline и агент работают с BM25-retrieval (top-20 / top-10+6).
  Это разрешено заданием при явной фиксации в отчёте.
- Раннеры: `scripts/run_cub_baseline.py`, `scripts/run_cub_agent.py`
  (ключи через `SCIAUDIT_API_KEYS`, resume, защита от дневной квоты).
