# Воспроизведение SciAudit

[Главная и статус сдачи](README.md) · [Карта структуры](reports/repository-layout-ru.md)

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

Исходные тексты и настройки сохранены для воспроизведения. Исторический прогон ResNet и старые журналы не входят в командный комплект.
