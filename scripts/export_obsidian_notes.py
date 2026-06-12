from __future__ import annotations

import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "catalog.json"
NOTES_DIR = Path("H:/007_Baza_Obsidian/HERMES_OBSID/Obsidian AI Studio")
PROJECTS_DIR = NOTES_DIR / "projects"
DECISIONS_DIR = NOTES_DIR / "decisions"

SELECTED_ORDER = [
    "startup_analyst",
    "competitive_intelligence_agent",
    "research_team",
    "hybrid_rag_system",
    "multimodal_rag",
    "youtube_transcript_rag",
    "ai_customer_support_agent",
]


def load_catalog() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def wikilink(name: str) -> str:
    return f"[[{name}]]"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")
    print(f"wrote {path}")


def project_note_name(p: dict) -> str:
    return p["name"]


def project_card(p: dict) -> str:
    keys = ", ".join(f"`{k}`" for k in p.get("env_keys", [])) or "нет/не указаны"
    deps = ", ".join(f"`{d}`" for d in p.get("dependencies", [])[:20]) or "не извлечены"
    tags = ", ".join(f"#{t.replace(' ', '_').replace('/', '_')}" for t in p.get("tags", []))
    return f"""# {p['title']}

> Категория: `{p['category']}`  
> Исходный путь: `{p['relative_path']}`  
> Сложность запуска: **{p['complexity']}**  
> Приоритетный score: **{p['score']}**

## Что делает

{p.get('description') or 'Описание не извлечено из README.'}

## Почему интересно для Obsidian AI Studio

{p.get('recommended_reason') or 'Может быть полезен как дополнительный модуль после базовой сборки.'}

## Зависимости и ключи

- UI: {', '.join(p.get('ui', [])) or 'не определён'}
- API/env ключи: {keys}
- Основные зависимости: {deps}
- Python-файлов: {p.get('python_files', 0)}
- Всего файлов: {p.get('file_count', 0)}

## Возможная роль в системе

- Research / анализ: {'да' if 'Research' in p.get('tags', []) else 'опционально'}
- RAG / база знаний: {'да' if 'RAG' in p.get('tags', []) else 'опционально'}
- Business MVP: {'да' if 'Business MVP' in p.get('tags', []) else 'опционально'}
- Multimodal/OCR: {'да' if ('Multimodal' in p.get('tags', []) or 'OCR/Documents' in p.get('tags', [])) else 'опционально'}

## Что надо доработать перед использованием

- [ ] Проверить запуск в отдельном venv.
- [ ] Вынести ключи в единый `.env` слой Obsidian AI Studio.
- [ ] Добавить экспорт результатов в Markdown.
- [ ] Добавить логирование стоимости/ошибок.
- [ ] Проверить качество ответов и источники.

## Связанные заметки

- [[00 - Obsidian AI Studio]]
- [[01 - Карта проектов]]
- [[03 - Roadmap]]

{tags}
"""


def main() -> None:
    catalog = load_catalog()
    projects = catalog["projects"]
    by_name = {p["name"]: p for p in projects}
    selected = [by_name[name] for name in SELECTED_ORDER if name in by_name]

    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    DECISIONS_DIR.mkdir(parents=True, exist_ok=True)

    today = date.today().isoformat()

    write(NOTES_DIR / "00 - Obsidian AI Studio.md", f"""# Obsidian AI Studio

Дата старта: {today}

**Obsidian AI Studio** — локальная AI/MVP-лаборатория поверх репозитория `Hands-On-AI-Engineering`: каталогизация проектов, отбор полезных модулей, локальный dashboard и экспорт результатов в Obsidian.

## Главная идея

Не складывать весь код в Obsidian, а держать два слоя:

1. **Кодовая зона:** `H:/AI_LAB/Obsidian-AI-Studio`
2. **Зона знаний:** эта папка Obsidian `H:/007_Baza_Obsidian/HERMES_OBSID/Obsidian AI Studio`

## Стартовая сборка

{chr(10).join(f'- [[{project_note_name(p)}]] — {p["recommended_reason"]}' for p in selected)}

## Навигация

- [[01 - Карта проектов]]
- [[02 - Лучшие проекты для MVP]]
- [[03 - Roadmap]]
- [[04 - Локальный dashboard]]
- [[05 - Production hardening]]

## Текущий статус

- [x] Создана рабочая папка кода.
- [x] Закреплён локальный clone исходного репозитория.
- [x] Сгенерирован каталог подпроектов.
- [x] Создан MVP Streamlit dashboard.
- [x] Созданы стартовые Obsidian-заметки.
- [ ] Подключить запуск выбранных подпроектов из dashboard.
- [ ] Добавить экспорт результатов агентов в Markdown.
- [ ] Унифицировать `.env` и провайдеров моделей.

#ObsidianAIStudio #AI_MVP #Research #RAG
""")

    category_lines = []
    for category, count in catalog["stats"].get("categories", {}).items():
        category_lines.append(f"- **{category}**: {count}")
    project_table = "\n".join(
        f"| [[{project_note_name(p)}]] | {p['category']} | {p['complexity']} | {p['score']} | {', '.join(p.get('ui', [])) or '-'} |"
        for p in selected
    )
    write(NOTES_DIR / "01 - Карта проектов.md", f"""# Карта проектов

Источник: `Hands-On-AI-Engineering`  
Всего каталогизировано подпроектов: **{catalog['stats']['total_projects']}**

## Категории

{chr(10).join(category_lines)}

## Приоритетная карта

| Проект | Категория | Сложность | Score | UI |
|---|---:|---:|---:|---|
{project_table}

## Как пользоваться картой

1. Сначала смотреть только приоритетные проекты.
2. Для каждого проекта проверять: бизнес-ценность, API-ключи, сложность запуска, возможность экспорта в Obsidian.
3. Не переносить всё подряд в продукт; каждый модуль должен закрывать конкретный сценарий.

Связано: [[00 - Obsidian AI Studio]], [[02 - Лучшие проекты для MVP]], [[04 - Локальный dashboard]]
""")

    best_sections = "\n".join(
        f"### {i}. [[{project_note_name(p)}]]\n\n{p['recommended_reason']}\n"
        for i, p in enumerate(selected, 1)
    )
    write(NOTES_DIR / "02 - Лучшие проекты для MVP.md", f"""# Лучшие проекты для MVP

## Рекомендуемая стартовая семёрка

{best_sections}

## Первый целевой продуктовый сценарий

**AI Startup/MVP Research Studio**

Поток:

1. Ввод идеи или ссылки на компанию.
2. Анализ рынка и конкурентов.
3. Поиск и синтез информации.
4. RAG по документам, видео и заметкам.
5. Генерация PRD, MVP roadmap и списка рисков.
6. Экспорт результата в Obsidian.

## Почему именно так

Эта сборка ближе всего к твоему процессу: итеративный brainstorming → анализ → структурированные документы → сохранение в Obsidian.
""")

    write(NOTES_DIR / "03 - Roadmap.md", """# Roadmap Obsidian AI Studio

## v0.1 — Каталог и dashboard

- [x] Локальная копия исходного репозитория.
- [x] Каталог проектов в JSON.
- [x] Streamlit dashboard с фильтрами.
- [x] Obsidian-заметки и карточки проектов.

## v0.2 — Запуск выбранных модулей

- [ ] Выбрать 3 первых подпроекта для реального запуска.
- [ ] Сделать единый `.env` файл.
- [ ] Добавить launch-команды в dashboard.
- [ ] Проверить запуск каждого модуля отдельно.

## v0.3 — Экспорт результатов в Obsidian

- [ ] Единый Markdown exporter.
- [ ] Шаблоны: PRD, MVP plan, Competitor report, Research brief.
- [ ] Wikilinks между идеями, рынками, конкурентами и источниками.

## v0.4 — Единая AI/MVP-лаборатория

- [ ] Общий workflow: idea → research → RAG → PRD → roadmap.
- [ ] Источники и citations.
- [ ] Логи стоимости и токенов.
- [ ] Evaluation: groundedness, completeness, hallucination checks.
""")

    write(NOTES_DIR / "04 - Локальный dashboard.md", """# Локальный dashboard

Код dashboard:

```text
H:/AI_LAB/Obsidian-AI-Studio/app.py
```

Запуск:

```bash
cd /h/AI_LAB/Obsidian-AI-Studio
python scripts/build_catalog.py
python -m pip install -r requirements.txt
streamlit run app.py
```

Альтернатива через uv:

```bash
cd /h/AI_LAB/Obsidian-AI-Studio
uv run --with streamlit streamlit run app.py
```

## Текущие возможности

- Показывает количество проектов и категорий.
- Фильтрует по категории, сложности, поисковому запросу.
- Показывает приоритетные проекты для MVP.
- Показывает API/env ключи и зависимости.
- Показывает README-фрагменты подпроектов.

## Следующие улучшения

- Кнопка `Запустить проект`.
- Кнопка `Создать Obsidian-карточку`.
- Кнопка `Сгенерировать PRD/MVP документ`.
- Единая панель API-ключей.
""")

    write(NOTES_DIR / "05 - Production hardening.md", """# Production hardening

Перед превращением выбранных демо в реальный продукт нужно добавить:

## Безопасность

- [ ] Секреты только через `.env`/secret manager.
- [ ] Не хранить `.db`, `.pyc`, session files в git.
- [ ] Проверить prompt injection для RAG/browser agents.
- [ ] Human approval для действий с внешними системами.

## Надёжность

- [ ] Retry/fallback для API-вызовов.
- [ ] Error boundaries в UI.
- [ ] Логи и trace каждого agent run.
- [ ] Ограничения размера файлов и времени выполнения.

## Качество AI-ответов

- [ ] Citations/source tracking.
- [ ] Groundedness checks.
- [ ] Evaluation набор вопросов.
- [ ] Cost/token logging.

## Деплой

- [ ] Dockerfile/compose.
- [ ] CI для lint/test.
- [ ] Health checks.
- [ ] Backup для локальных данных.
""")

    for p in selected:
        write(PROJECTS_DIR / f"{project_note_name(p)}.md", project_card(p))

    write(DECISIONS_DIR / "0001 - Стартовая архитектура.md", """# 0001 - Стартовая архитектура

## Решение

Obsidian AI Studio строится как два независимых слоя:

1. Кодовая зона: `H:/AI_LAB/Obsidian-AI-Studio`
2. Obsidian-зона знаний: `H:/007_Baza_Obsidian/HERMES_OBSID/Obsidian AI Studio`

## Причина

Если положить весь Python-репозиторий в vault, Obsidian будет засоряться `.py`, `.db`, `.env`, assets и lock-файлами. Поэтому Obsidian хранит аналитическую карту, решения, карточки проектов и результаты работы агентов, а код живёт отдельно.

## Последствия

- Проще поддерживать vault чистым.
- Можно обновлять исходный репозиторий отдельно.
- Dashboard может связывать код и заметки.
""")


if __name__ == "__main__":
    main()
