from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

DEFAULT_NOTES_DIR = Path("H:/007_Baza_Obsidian/HERMES_OBSID/Obsidian AI Studio")


@dataclass(frozen=True)
class ReportInput:
    title: str
    module_slug: str
    report_type: str
    source: str
    content: str
    tags: list[str] = field(default_factory=list)
    template: str | None = None
    created: str = field(default_factory=lambda: date.today().isoformat())


def slugify(value: str, fallback: str = "report") -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
    ascii_value = ascii_value.lower()
    ascii_value = re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")
    ascii_value = re.sub(r"-{2,}", "-", ascii_value)
    return ascii_value or fallback


def _frontmatter_list(values: list[str]) -> str:
    if not values:
        return "[]"
    return "\n" + "\n".join(f"  - {v}" for v in values)


def _tag_line(tags: list[str]) -> str:
    normalized = []
    for tag in tags:
        clean = tag.strip().replace(" ", "-").replace("_", "-")
        clean = re.sub(r"[^A-Za-z0-9А-Яа-яёЁ-]", "", clean)
        if clean:
            normalized.append("#" + clean)
    return " ".join(normalized)


def build_report_markdown(report: ReportInput) -> str:
    title = report.title.strip() or "Untitled report"
    if report.template:
        from src.report_templates import render_template
        body = render_template(
            report.template,
            title=title,
            source=report.source,
            module_slug=report.module_slug,
            agent_output=report.content,
        ).strip()
    else:
        body = report.content.strip() or "_Пустой отчёт._"
    tags = ["obsidian-ai-studio", report.report_type, *report.tags]
    tag_line = _tag_line(report.tags)
    escaped_source = report.source.replace('"', '\\"')
    frontmatter_tags = _frontmatter_list(tags)
    template_line = f"template: {report.template}\n" if report.template else ""
    return f"""---
type: ai-agent-report
created: {report.created}
module: {report.module_slug}
report_type: {report.report_type}
source: "{escaped_source}"
{template_line}tags:{frontmatter_tags}
---

# {title}

## Контекст

- Модуль: [[{report.module_slug}]]
- Тип отчёта: `{report.report_type}`
- Источник: {report.source or 'manual paste'}
- Создано: {report.created}

## Результат

{body}

## Связано

- [[00 - Obsidian AI Studio]]
- [[04 - Локальный dashboard]]
- [[03 - Roadmap]]

{tag_line}
""".rstrip() + "\n"


def unique_report_path(reports_dir: Path, slug: str) -> Path:
    candidate = reports_dir / f"{slug}.md"
    if not candidate.exists():
        return candidate
    index = 2
    while True:
        candidate = reports_dir / f"{slug}-{index}.md"
        if not candidate.exists():
            return candidate
        index += 1


def export_report(report: ReportInput, notes_dir: Path = DEFAULT_NOTES_DIR) -> Path:
    reports_dir = notes_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(report.title)
    path = unique_report_path(reports_dir, slug)
    path.write_text(build_report_markdown(report), encoding="utf-8")
    return path
