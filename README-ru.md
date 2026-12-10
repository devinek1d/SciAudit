# SciAudit

Мы сравниваем бейзлайн с одним вызовом языковой модели и агента, который ищет доказательства в статье и перепроверяет черновой вердикт. [Отчёт](reports/report-ru.md) описывает методику, эксперименты и ограничения. [Вклад участников](reports/contributions-ru.md)

Для сдачи подготовлены [отчёт в PDF](output/submission/SciAudit-report-ru.pdf) и [презентация PowerPoint](output/submission/SciAudit-defense-ru.pptx) на русском языке. Итоговое сравнение охватывает Alfarra и CUB. [Чек-лист сдачи](reports/submission-checklist-ru.md)

## Данные и прогоны

В основном сравнении 12 утверждений из двух статей. Бейзлайн и агент используют одну локальную модель Qwen3.5-0.8B Q4_K_M и сервер llama.cpp. Бейзлайн получает статью за один вызов. Агент ищет фрагменты по BM25, получает черновик и перепроверяет его с дополнительными блоками.

- [Утверждения и версии статей](data/submission/)
- [Дополнительные таблицы из приложения CUB](data/reference/cub_appendix_pages.json)
- [Сырые ответы бейзлайна](data/submission/llm_raw.jsonl) и [агента](data/submission/agent_raw.jsonl)
- [Метрики CUB на Qwen](reports/cub_qwen_metrics.json) и [зафиксированные параметры Qwen](data/holdout/freeze.json)
- [Сверка с источниками и лист рецензирования](reports/cross-review-ru.md)

## Как воспроизвести результаты

Из корня репозитория установи зависимости командой `python -m pip install -r requirements.txt` в Python 3.12. Для новых прогонов [запусти llama.cpp с зафиксированными весами](scripts/run_baseline.md). Укажи новые пути для сырых ответов и журналов.

```powershell
python run.py --method baseline --input data/submission/inputs.jsonl --output tmp/replay/llm_raw.jsonl --logs tmp/replay/baseline
python run.py --method agent --input data/submission/inputs.jsonl --output tmp/replay/agent_raw.jsonl --logs tmp/replay/agent
```

Сохранённые результаты можно проверить без запуска модели и без API-ключа.

```powershell
python scripts/verify_evaluation.py
python scripts/score_qwen_cub.py --require-complete
python scripts/score_agreed_qwen.py --check
python scripts/build_submission.py
```

При каждом обновлении GitHub Actions проверяет сохранённые результаты и собирает архив. [Запуски GitHub Actions](https://github.com/devinek1d/SciAudit/actions)

Файлы для загрузки находятся в `output/submission/`. Ранние прогоны и черновики доступны через [снимок истории](https://github.com/devinek1d/SciAudit/tree/d1dd0fe).

## Ручная разметка и согласование

Команда `python scripts/check_submission.py` сверяет покрытие обязательных файлов по всем 12 утверждениям. В `main` есть 12 исходных ручных записей, 12 рецензий и 12 согласованных меток. По CUB приняты все 12 исправлений ответов Qwen. [Лист сверки 12 ответов CUB на Qwen](reports/independent-review/cub-qwen-review-ru.md). Для обоих методов и обеих статей внесены раздельные замеры по каждому утверждению. [Сводка времени](data/submission/human_time_summary.json)

Формы и порядок записи для всех пяти обязательных JSONL собраны в инструкции. [Формы ручной разметки](reports/independent-review/records-ru.md)

Для импорта одной записи передай путь к JSON-файлу участника. Параметр `--kind` принимает `manual`, `llm_corrected`, `agent_corrected`, `review` или `final`. Поля описаны в схемах разметки и рецензии. [Схема разметки](schemas/student_annotation.schema.json) · [Схема рецензии](schemas/review.schema.json)

```powershell
python scripts/collect_annotation.py --kind review --record path/to/actual-review.json
python scripts/check_submission.py
```
