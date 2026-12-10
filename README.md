# SciAudit

**От научной статьи к проверенной разметке с помощью LLM-агента**

Сравниваем, как студент, один вызов LLM и многошаговый агент проверяют утверждения по полному тексту статьи. Основная статья — Alfarra et al. о test-time adaptation (TTA), вторая командная — Hagström et al. о CUB. Всего 12 утверждений, по 6 на статью. ResNet в комплект сдачи не входит.

[Отчёт](reports/report-ru.md) · [Самопроверка](reports/review-guide-ru.md) · [Чек-лист сдачи](reports/submission-checklist-ru.md) · [Вклад участников](reports/contributions-ru.md)

## Что уже есть

- Полные тексты двух статей с ID каждого блока, [12 входов](data/submission/inputs.jsonl) и по 12 неизменённых ответов [бейзлайна](data/submission/llm_raw.jsonl) и [агента](data/submission/agent_raw.jsonl).
- [Манифест устойчивости](data/robustness/manifest.jsonl): два варианта для каждого из 12 утверждений. Сохранены 24 ответа агента; независимое подтверждение эквивалентности ещё не внесено.
- [Отчёт в PDF](output/submission/SciAudit-report-ru.pdf) и [слайды](output/submission/SciAudit-defense-ru.pptx) по согласованным меткам. Отдельно указаны ограничения замеров и контрольного сравнения.

По [согласованным меткам](reports/agreed-results.json) на TTA полнота ссылок агента выше (5/11 против 1/11), а совпадение вердиктов ниже (0/6 против 2/6). Контрольная оценка CUB приведена отдельно.

## Как проверить

Из корня репозитория, Python 3.12:

```bash
python -m pip install -r requirements.txt
python scripts/validate.py --kind paper --path data/papers/SYNTH_P01.json
python scripts/validate.py --kind input --path data/submission/inputs.jsonl
python scripts/validate.py --kind prediction --path data/submission/agent_raw.jsonl --inputs data/submission/inputs.jsonl
python scripts/check_submission.py --data-dir data/submission
```

Эти команды не требуют ключа. Последняя сейчас сообщает, чего не хватает для сдачи. [Как повторить прогоны с моделями](README-ru.md#как-воспроизвести-результаты) · [Карта файлов по заданию](reports/repository-layout-ru.md)

## Статус сдачи

- Исходная ручная разметка, исправленные ответы, перекрёстные проверки и согласованные метки собраны в \`data/submission/\`.
- Полная проверка не проходит, пока для части отдельных записей нет замеров. \`null\` означает, что отдельное время не предоставлено; известные суммы находятся в \`data/submission/human_time_summary.json\`. [Результат проверки](reports/submission-validation-ru.md).
- CUB выделена для [контрольной оценки](reports/cub-control-evaluation-ru.md) по подтверждению участника. TTA остаётся набором разработки.

Перед отправкой ссылки проверьте доступ преподавателя к рабочей ветке.
