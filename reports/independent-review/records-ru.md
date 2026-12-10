# Записи ручной разметки и проверки

Разметка охватывает `alfarra_01`–`alfarra_06` и `cub_01`–`cub_06`. Автор проверяет утверждения и ответы двух методов по своей статье. Напарник проверяет те же утверждения по первоисточнику, затем участники согласуют итоговые метки. [Утверждения](../../data/submission/inputs.jsonl) · [Рецензии](../../data/submission/reviews.jsonl)

| Файл в `data/submission/` | Кто заполняет | Что записать для каждого утверждения |
| --- | --- | --- |
| `manual.jsonl` | Автор утверждения | Свой вердикт, ID доказательств, обоснование и время ручной разметки. |
| `llm_corrected.jsonl` | Автор утверждения | Вердикт и доказательства после просмотра ответа бейзлайна, список исправлений и время сверки. |
| `agent_corrected.jsonl` | Автор утверждения | Вердикт и доказательства после просмотра ответа агента, список исправлений и время сверки. |
| `reviews.jsonl` | Напарник | Результат проверки оригинала, согласие или расхождение с автором и обоснование. При расхождении укажи предлагаемый вердикт и ID блоков. |
| `final_annotations.jsonl` | Автор и напарник | Один согласованный вердикт на утверждение, ID доказательств, обоснование, ID обоих участников и фактическое время. |

## Формат записи

Скопируй форму в отдельный JSON-файл и заполни поля по итогам своей проверки. `null` в обязательных полях обозначает незаполненную форму. Для `manual` оставь `reviewer_id` равным `null` и `changes_from_raw` пустым. Для исправлений укажи метод `llm_corrected` или `agent_corrected` и перечисли конкретные изменения. Для `final` укажи ID напарника и статус `agreed` или `resolved`. [Схема разметки](../../schemas/student_annotation.schema.json)

```json
{
  "instance_id": null,
  "method": "manual",
  "verdict": null,
  "supporting_eids": [],
  "rationale": null,
  "annotator_id": null,
  "reviewer_id": null,
  "changes_from_raw": [],
  "review_status": "draft",
  "human_minutes": null
}
```

Для независимой рецензии используй поля ниже. Если есть другое решение, добавь `suggested_verdict` и `suggested_eids`. Время проверки можно указать в `note`. [Схема рецензии](../../schemas/review.schema.json)

```json
{
  "instance_id": null,
  "author_id": null,
  "reviewer_id": null,
  "agreed": null,
  "source_checked": null,
  "note": null
}
```

Импорт добавляет одну заполненную запись в нужный JSONL. Для остальных файлов поменяй `--kind` на соответствующий метод. Проверка готовности покажет, для каких утверждений ещё нужны записи.

Чтобы внести подтверждённое исправление с реальным замером вместо существующего черновика или записи без времени, укажи `--replace-incomplete`.

```powershell
python scripts/collect_annotation.py --kind review --record path/to/review.json
python scripts/check_submission.py
```

Для подтверждения перефразировок напарник сверяет каждую пару с оригиналом и записывает отдельную строку в `data/review/paraphrase_reviews.jsonl`. Укажи `source_instance_id`, `variant_instance_id`, `reviewer_id`, `equivalent` и `note`. Манифесты фиксируют входы уже проведённого эксперимента. [Пары Alfarra](../../data/robustness/manifest.jsonl) · [Пары CUB](../../data/robustness-cub/manifest.jsonl)

[Что сверить по новым ответам CUB на Qwen](cub-qwen-pending-ru.md). Вердикты, доказательства и списки правок доступны в записях каждого метода. [Бейзлайн](../../data/submission/llm_corrected.jsonl) · [Агент](../../data/submission/agent_corrected.jsonl)
