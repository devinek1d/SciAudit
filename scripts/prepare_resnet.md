# Подготовка статьи ResNet для SciAudit

Источники одной версии: [HTML arXiv](https://arxiv.org/html/1512.03385v1) и [PDF arXiv](https://arxiv.org/pdf/1512.03385v1). Идентификатор в данных проекта — `arxiv-1512.03385v1`.

Из корня проекта, в PowerShell:

```powershell
python -m pip install beautifulsoup4==4.15.0 pymupdf==2.1
New-Item -ItemType Directory -Force tmp/pdfs | Out-Null
curl.exe --fail --location https://arxiv.org/html/1512.03385v1 -o tmp/pdfs/1512.03385v1.html
curl.exe --fail --location https://arxiv.org/pdf/1512.03385v1 -o tmp/pdfs/1512.03385v1.pdf
python scripts/prepare_resnet.py tmp/pdfs/1512.03385v1.html tmp/pdfs/1512.03385v1.pdf
```

Скрипт обновляет `data/papers/arxiv-1512.03385v1.json` и запись этой статьи в `data/submission/paper_sources.jsonl`. Структура соответствует [схеме статьи](https://github.com/mcpushka/project-repo/blob/main/schemas/paper.schema.json) и [примеру метаданных](https://github.com/mcpushka/project-repo/blob/main/data/examples/paper_sources.jsonl).

Порядок блоков следует HTML arXiv. Страницы таблиц, подписей и коротких блоков сверены с PDF. Страницы абзацев сопоставлены по совпадениям текста, а диапазон обозначает, что текст найден на двух соседних страницах. Таблицы сохраняют порядок строк и ячеек, а объединения помечены `rowspan` и `colspan`. Формулы представлены в TeX. Для рисунков сохранены подписи, а графическое содержимое нужно смотреть в PDF.

PDF и JSON с полным текстом предназначены для локальной работы. Для публичного репозитория используй ссылки на arXiv и скрипт подготовки с учётом [лицензии источника](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html).
