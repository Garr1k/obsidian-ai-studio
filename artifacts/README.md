# Artifacts

Эта папка предназначена для результатов работы модулей, которые dashboard может автоматически подтягивать во вкладке `Результаты модулей`.

## Формат

```text
artifacts/
  <module_slug>/
    <result-name>.md
    <result-name>.txt
    <result-name>.json
```

Примеры module slug:

- `startup_analyst`
- `competitive_intelligence_agent`
- `youtube_transcript_rag`

## CLI

Список найденных результатов:

```bash
python scripts/collect_results.py list
```

Показать последний результат модуля:

```bash
python scripts/collect_results.py show-latest startup_analyst
```

Экспортировать последний результат в Obsidian:

```bash
python scripts/collect_results.py export-latest startup_analyst
```

## Стандартная запись output

Любой модуль/обёртка может записать результат так:

```bash
python scripts/write_artifact.py startup_analyst --title "My startup report" --content-file result.md
```

Или через stdin:

```bash
some_command | python scripts/write_artifact.py startup_analyst --title "My startup report"
```

При запуске через `scripts/launch_module.py` модуль получает переменные окружения:

```text
OAIS_ARTIFACTS_DIR
OAIS_MODULE_ARTIFACTS_DIR
OAIS_MODULE_SLUG
```

См. также `adapters/README.md`.
