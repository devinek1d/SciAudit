# Структура репозитория по заданию

Шаблон из §8 рекомендует имена модулей в `src/`. У нас те же операции разнесены между рабочими точками запуска. Для сдачи сначала проверьте команды и данные, а не переименовывайте работающий код ради дерева папок.

| Что просит задание | Где находится | Что проверить |
| --- | --- | --- |
| Общий вход `run.py --method baseline/agent` | [run.py](../run.py) | Для нового запуска укажите модель и доступный endpoint; сверку сохранённых файлов можно делать без API. |
| Загрузка статьи и однопроходный бейзлайн | [run.py](../run.py), [CUB runner](../scripts/run_cub_baseline.py) | Входом служат claim и полный текст или заранее описанный автоматический отбор, без готового evidence. |
| Поиск, вердикт и отдельная перепроверка | [run_agent.py](../run_agent.py), [CUB runner](../scripts/run_cub_agent.py) | По журналу видно черновик, повторный поиск и второй вызов. |
| Схемы, проверка и метрики | [schemas/](../schemas/), [validate.py](../scripts/validate.py), [check_submission.py](../scripts/check_submission.py), [score.py](../scripts/score.py) | Неверный ID блока отклоняется. Для итоговых метрик нужны согласованные метки. |
| Машиночитаемые статьи, claims и сырые ответы | [data/papers/](../data/papers/), [data/submission/](../data/submission/) | 6 Alfarra и 6 CUB, одинаковые ID в обоих raw-файлах. `SYNTH_P01.json` — только пример для проверки схемы. |
| Правки, независимая проверка и итог | [Лист перекрёстной проверки](cross-review-ru.md) | `manual.jsonl` неполный; `llm_corrected.jsonl`, `agent_corrected.jsonl`, `reviews.jsonl`, `final_annotations.jsonl` нужно заполнить подтверждёнными записями. |
| Устойчивость | [inputs](../data/robustness/inputs.jsonl) · [manifest](../data/robustness/manifest.jsonl) · [predictions](../data/robustness/predictions.jsonl) | 24 варианта на 12 утверждений. Отметки эквивалентности проставляют участники после проверки. |
| Логи, тесты, отчёт и вклад | [logs/](../logs/), [tests/](../tests/), [отчёт](report-ru.md), [вклад](contributions-ru.md) | Добавьте ссылки на вклад и подтверждённые решения, обновите экспорт отчёта. |

Названия полей вроде `instance_id`, `verdict` и `human_minutes` не переводим: они заданы форматом. Официальные названия моделей и цитаты из статей сохраняем в оригинале.
