# SciAudit

Мы сравниваем бейзлайн с одним вызовом языковой модели и агента, который ищет доказательства в статье и перепроверяет черновой вердикт. [Отчёт](reports/report-ru.md) описывает методику, эксперименты и ограничения. [Вклад участников](reports/contributions-ru.md)

Для сдачи подготовлены [отчёт в PDF](output/submission/SciAudit-report-ru.pdf) и [презентация PowerPoint](output/submission/SciAudit-defense-ru.pptx) на русском языке. Итоговое сравнение охватывает Alfarra и CUB. Отдельная контрольная оценка в комплекте отсутствует. [Чек-лист сдачи](reports/submission-checklist-ru.md)

Начните с [карты проверки](reports/review-guide-ru.md). Актуальные командные сырые ответы — [бейзлайн](data/submission/llm_raw.jsonl) и [агент](data/submission/agent_raw.jsonl), по 12 записей. [Варианты устойчивости](data/robustness/inputs.jsonl) и [сохранённые ответы](data/robustness/predictions.jsonl) содержат только TTA и CUB. Отдельные журналы старых экспериментов сохранены для сверки, не для включения в финальную разметку.

## Данные и прогоны

| Набор | Входные данные | Ответы и журналы |
| --- | --- | --- |
| Alfarra et al., основная статья команды о TTA | [Утверждения](data/submission/inputs.jsonl) | [Бейзлайн](data/submission/llm_raw.jsonl), [агент](data/submission/agent_raw.jsonl), [журнал бейзлайна](logs/baseline-local-02/), [журнал агента](logs/agent-local-01/) |
| Hagström et al., CUB | [Шесть утверждений CUB](data/robustness-cub/original_inputs.jsonl) | [Бейзлайн](data/submission/llm_raw_cub.jsonl), [агент](data/submission/agent_raw_cub.jsonl), [тест устойчивости](data/robustness-cub/) |
| Журналы устойчивости Qwen, включая прогоны Alfarra | [Исходные входы](data/robustness/original_inputs.jsonl), [16 вариантов](data/robustness/variant_inputs.jsonl), [исторический манифест](data/frozen/qwen-2026/robustness-manifest.jsonl), [параметры повторного прогона](data/holdout/freeze.json) | [Журналы оригиналов](logs/robustness-original-02/), [журналы вариантов](logs/robustness-agent-03/) |

В [листе перекрёстной проверки](reports/cross-review-ru.md) указаны страницы и доказательства по обеим командным статьям. В [разборе ответов Alfarra](reports/prediction-review.md) перечислены предлагаемые исправления. Независимые решения участников, время ручной проверки и согласованные метки ещё не зафиксированы.

## Как воспроизвести результаты

Используй Python 3.12. Команды запускаются из корня репозитория. Установи зависимости командой `python -m pip install -r requirements.txt`.

Для проверки сохранённых прогонов выполни команды ниже. Ключ API для них не нужен.

```powershell
python scripts/verify_evaluation.py
python scripts/verify_team.py
```

Первая команда проверяет прогоны Qwen и пересчитывает `reports/evaluation_results.json`. Вторая сверяет ответы CUB с сырыми журналами и пересчитывает `reports/team_metrics.json`, включая сравнение чернового и итогового ответов.

Для нового прогона Qwen запусти локальную модель с зафиксированными весами по [инструкции llama.cpp](scripts/run_baseline.md). В примерах используются отдельные папки для повторных прогонов, чтобы сохранить исходные журналы.

```powershell
python run.py --method baseline --input data/frozen/qwen-2026/alfarra_inputs.jsonl --output tmp/replay/alfarra-baseline.jsonl --logs tmp/replay/alfarra-baseline --model qwen3.5-0.8b-q4-k-m --endpoint http://127.0.0.1:8791/v1/chat/completions --constrain-json
python run.py --method agent --input data/frozen/qwen-2026/alfarra_inputs.jsonl --output tmp/replay/alfarra-agent.jsonl --logs tmp/replay/alfarra-agent
python run_agent.py --input data/robustness/original_inputs.jsonl --output tmp/replay/robustness-original.jsonl --logs tmp/replay/robustness-original
python run_agent.py --input data/robustness/variant_inputs.jsonl --output tmp/replay/robustness-variants.jsonl --logs tmp/replay/robustness-variants
```

Для новых запусков CUB нужен доступ к Gemini. Пути к зафиксированным вводам форматирования разрешаются внутри текущей копии репозитория. [Инструкции и код для CUB](reports/cub-report-section.md)

Подготовленный JSON статей уже включён в архив. Для повторного извлечения используй команду `python scripts/prepare_alfarra.py output/pdf/alfarra24a.pdf` с PyMuPDF 2.1. Скрипт `python scripts/prepare_evaluation.py` заново собирает входы Qwen и пересоздаёт манифест фиксации. Запускай его в отдельной копии. Команда `python scripts/build_submission.py` собирает локальный архив и сверяет вложения с файлами рабочей копии.

Локальный архив содержит текст статей в JSON и в журналах запросов. Если разрешение на публичное распространение полного текста отсутствует, для публичной версии используй ссылки издателей и скрипты подготовки.
