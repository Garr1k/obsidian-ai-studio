from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES_DIR = ROOT / "templates"


@dataclass(frozen=True)
class ReportTemplate:
    slug: str
    title: str
    description: str
    path: Path


TEMPLATE_DEFS: tuple[tuple[str, str, str], ...] = (
    ("startup-analysis", "Startup Analysis", "Due diligence и первичный анализ компании/идеи."),
    ("competitor-battlecard", "Competitor Battlecard", "Конкурентная карточка для positioning/sales."),
    ("youtube-summary", "YouTube Summary", "Конспект видео с timestamp notes и action items."),
    ("research-brief", "Research Brief", "Исследовательская записка с claims/evidence."),
    ("mvp-prd", "MVP PRD", "Структура PRD и MVP roadmap."),
    ("technical-architecture", "Technical Architecture", "Техническая архитектура решения."),
)


def list_templates() -> list[ReportTemplate]:
    return [
        ReportTemplate(slug=slug, title=title, description=description, path=TEMPLATES_DIR / f"{slug}.md")
        for slug, title, description in TEMPLATE_DEFS
    ]


def get_template(slug: str) -> ReportTemplate:
    for template in list_templates():
        if template.slug == slug:
            return template
    known = ", ".join(t.slug for t in list_templates())
    raise KeyError(f"Unknown report template {slug!r}. Known templates: {known}")


def render_template(slug: str, *, title: str, source: str, module_slug: str, agent_output: str) -> str:
    template = get_template(slug)
    text = template.path.read_text(encoding="utf-8")
    replacements = {
        "{{title}}": title.strip() or "Untitled report",
        "{{source}}": source.strip() or "manual paste",
        "{{module_slug}}": module_slug.strip(),
        "{{agent_output}}": agent_output.strip() or "_Пустой результат агента._",
    }
    for token, value in replacements.items():
        text = text.replace(token, value)
    return text.strip() + "\n"
