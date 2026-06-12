from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
SOURCE_REPO = ROOT / "vendor" / "Hands-On-AI-Engineering"
DATA_DIR = ROOT / "data"
CATALOG_PATH = DATA_DIR / "catalog.json"

CATEGORIES = ["ai_agents", "rag_apps", "multimodal", "OCR", "audio"]

BUSINESS_KEYWORDS = {
    "startup": 5,
    "competitive": 5,
    "research": 4,
    "customer": 4,
    "support": 4,
    "rag": 4,
    "youtube": 3,
    "multimodal": 3,
    "ocr": 3,
    "document": 3,
    "finance": 2,
    "marketing": 4,
    "calendar": 2,
    "browser": 2,
    "knowledge": 4,
}

RECOMMENDED = {
    "startup_analyst": "Высокая ценность для анализа стартап-идей и due diligence.",
    "competitive_intelligence_agent": "Хорошая база для sales/market intelligence и battlecards.",
    "research_team": "Подходит как ядро исследовательского ассистента.",
    "hybrid_rag_system": "Сильная основа для базы знаний: vector + graph retrieval.",
    "multimodal_rag": "Перспективная база для персонального multimodal knowledge assistant.",
    "youtube_transcript_rag": "Практичный модуль для обучения и конспектов по видео.",
    "ai_customer_support_agent": "Коммерчески понятный customer support MVP.",
}


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except FileNotFoundError:
        return ""


def first_heading(markdown: str, fallback: str) -> str:
    for line in markdown.splitlines():
        line = line.strip()
        if line.startswith("#"):
            return line.strip("# ").strip() or fallback
    return fallback.replace("_", " ").title()


def first_description(markdown: str) -> str:
    lines = []
    for line in markdown.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith(("#", "<", "!", "[", "|", "```")):
            continue
        if s.startswith("-") and len(lines) == 0:
            continue
        if len(s) >= 35:
            lines.append(re.sub(r"\s+", " ", s))
        if len(" ".join(lines)) > 260:
            break
    return " ".join(lines)[:360]


def dependency_files(project_dir: Path) -> list[str]:
    return [p.name for p in [project_dir / "requirements.txt", project_dir / "pyproject.toml", project_dir / "uv.lock"] if p.exists()]


def env_keys(project_dir: Path) -> list[str]:
    env = project_dir / ".env.example"
    keys: list[str] = []
    if not env.exists():
        return keys
    for raw in read_text(env).splitlines():
        line = raw.strip().lstrip("\ufeff")
        if not line or line.startswith("#") or "=" not in line:
            continue
        key = line.split("=", 1)[0].strip()
        if key and key not in keys:
            keys.append(key)
    return keys


def dependency_names(project_dir: Path) -> list[str]:
    names: list[str] = []
    req = project_dir / "requirements.txt"
    if req.exists():
        for raw in read_text(req).splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or line.startswith("-"):
                continue
            name = re.split(r"[<>=!~\[]", line, 1)[0].strip()
            if name:
                names.append(name)
    pyproject = project_dir / "pyproject.toml"
    if pyproject.exists():
        txt = read_text(pyproject)
        for match in re.finditer(r'"([A-Za-z0-9_.-]+)(?:\[[^\]]+\])?(?:[<>=!~].*?)?"', txt):
            name = match.group(1)
            if name.lower() not in {"0", "1", "2", "3"}:
                names.append(name)
    # keep order, unique
    out = []
    for n in names:
        if n not in out:
            out.append(n)
    return out[:30]


def detect_ui(deps: Iterable[str], files: Iterable[Path]) -> list[str]:
    deps_l = {d.lower() for d in deps}
    ui = []
    if "streamlit" in deps_l:
        ui.append("Streamlit")
    if "gradio" in deps_l:
        ui.append("Gradio")
    file_names = {p.name for p in files}
    if "app.py" in file_names and not ui:
        ui.append("Python app")
    return ui


def classify_project(name: str, category: str, desc: str, deps: list[str]) -> list[str]:
    text = f"{name} {category} {desc} {' '.join(deps)}".lower()
    tags = []
    mapping = {
        "RAG": ["rag", "retrieval", "chromadb", "qdrant", "milvus"],
        "Agents": ["agent", "langgraph", "agno", "ag2", "autogen", "crewai", "smolagents"],
        "Research": ["research", "intelligence", "startup", "competitive", "market"],
        "OCR/Documents": ["ocr", "document", "pdf", "prescription", "invoice"],
        "Multimodal": ["multimodal", "image", "video", "audio", "vision"],
        "Business MVP": ["customer", "support", "marketing", "finance", "sales", "hotel", "travel"],
        "Local-first": ["ollama", "local", "whisper", "faster-whisper"],
    }
    for tag, needles in mapping.items():
        if any(n in text for n in needles):
            tags.append(tag)
    return tags or [category]


def score_project(name: str, category: str, desc: str, deps: list[str], keys: list[str]) -> int:
    text = f"{name} {category} {desc}".lower()
    score = 0
    for kw, value in BUSINESS_KEYWORDS.items():
        if kw in text:
            score += value
    if name in RECOMMENDED:
        score += 10
    if "rag" in category.lower():
        score += 3
    if len(keys) <= 2:
        score += 1
    if any(d.lower() in {"streamlit", "gradio"} for d in deps):
        score += 1
    return score


def complexity(py_count: int, key_count: int, dep_count: int) -> str:
    points = 0
    if py_count >= 6:
        points += 2
    elif py_count >= 3:
        points += 1
    if key_count >= 3:
        points += 2
    elif key_count >= 1:
        points += 1
    if dep_count >= 15:
        points += 2
    elif dep_count >= 7:
        points += 1
    if points <= 2:
        return "низкая"
    if points <= 4:
        return "средняя"
    return "высокая"


def main() -> None:
    if not SOURCE_REPO.exists():
        raise SystemExit(f"Source repo not found: {SOURCE_REPO}")

    projects = []
    for category in CATEGORIES:
        cat_dir = SOURCE_REPO / category
        if not cat_dir.exists():
            continue
        for project_dir in sorted(p for p in cat_dir.iterdir() if p.is_dir()):
            readme = read_text(project_dir / "README.md")
            files = [p for p in project_dir.rglob("*") if p.is_file()]
            py_count = sum(1 for p in files if p.suffix == ".py")
            deps = dependency_names(project_dir)
            keys = env_keys(project_dir)
            desc = first_description(readme)
            project = {
                "name": project_dir.name,
                "title": first_heading(readme, project_dir.name),
                "category": category,
                "relative_path": str(project_dir.relative_to(SOURCE_REPO)).replace("\\", "/"),
                "readme_path": str((project_dir / "README.md").relative_to(SOURCE_REPO)).replace("\\", "/") if (project_dir / "README.md").exists() else "",
                "description": desc,
                "python_files": py_count,
                "file_count": len(files),
                "dependency_files": dependency_files(project_dir),
                "dependencies": deps,
                "env_keys": keys,
                "ui": detect_ui(deps, files),
                "tags": classify_project(project_dir.name, category, desc, deps),
                "recommended_reason": RECOMMENDED.get(project_dir.name, ""),
            }
            project["complexity"] = complexity(py_count, len(keys), len(deps))
            project["score"] = score_project(project_dir.name, category, desc, deps, keys)
            projects.append(project)

    projects.sort(key=lambda p: (-p["score"], p["category"], p["name"]))
    stats = {
        "total_projects": len(projects),
        "categories": Counter(p["category"] for p in projects),
        "top_tags": Counter(tag for p in projects for tag in p["tags"]).most_common(20),
        "recommended": [p["name"] for p in projects if p["recommended_reason"]],
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.write_text(json.dumps({"stats": stats, "projects": projects}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {CATALOG_PATH}")
    print(f"Projects: {len(projects)}")
    print("Top 10:")
    for p in projects[:10]:
        print(f"- {p['name']} [{p['category']}] score={p['score']} complexity={p['complexity']}")


if __name__ == "__main__":
    main()
