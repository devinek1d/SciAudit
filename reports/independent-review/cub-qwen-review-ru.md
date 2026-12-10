# Сверка ответов Qwen по CUB

В предоставленной таблице все 12 исправлений отмечены как принятые. В таблице отсутствуют имя проверяющего и замеры времени, поэтому эти поля в записях оставлены пустыми. [Ответы бейзлайна](../../data/submission/llm_raw.jsonl) · [Ответы агента](../../data/submission/agent_raw.jsonl)

| ID | Метод | Исходный вердикт | Итоговый вердикт | Итоговые блоки | Решение |
| --- | --- | --- | --- | --- | --- |
| `cub_01` | Бейзлайн | `warranted` | `warranted` | b013 | Принято |
| `cub_01` | Агент | `contradicted` | `warranted` | b013 | Принято |
| `cub_02` | Бейзлайн | `warranted` | `warranted` | b079, b080 | Принято |
| `cub_02` | Агент | `warranted` | `warranted` | b079, b080 | Принято |
| `cub_03` | Бейзлайн | `warranted` | `warranted` | b042 | Принято |
| `cub_03` | Агент | `overclaimed` | `warranted` | b042 | Принято |
| `cub_04` | Бейзлайн | `warranted` | `warranted` | b028, b047, b048 | Принято |
| `cub_04` | Агент | `warranted` | `warranted` | b028, b047, b048 | Принято |
| `cub_05` | Бейзлайн | `warranted` | `warranted` | b035, b066 | Принято |
| `cub_05` | Агент | `contradicted` | `warranted` | b035, b066 | Принято |
| `cub_06` | Бейзлайн | `warranted` | `warranted` | b110 | Принято |
| `cub_06` | Агент | `contradicted` | `warranted` | b110 | Принято |
