from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from src.obsidian_exporter import slugify

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = ROOT / "artifacts"


@dataclass(frozen=True)
class ArtifactInput:
    module_slug: str
    title: str
    content: str
    source: str = "module output"
    tags: list[str] = field(default_factory=list)
    created: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))


@dataclass(frozen=True)
class WrittenArtifact:
    path: Path
    module_slug: str
    title: str
    created: str


def artifact_env_for_module(module_slug: str, root: Path = ROOT) -> dict[str, str]:
    artifacts_dir = root / "artifacts"
    module_dir = artifacts_dir / module_slug
    return {
        "OAIS_ARTIFACTS_DIR": str(artifacts_dir),
        "OAIS_MODULE_ARTIFACTS_DIR": str(module_dir),
        "OAIS_MODULE_SLUG": module_slug,
    }


def _tag_line(tags: list[str]) -> str:
    cleaned = []
    for tag in tags:
        value = tag.strip().replace(" ", "-").replace("_", "-")
        value = re.sub(r"[^A-Za-z0-9А-Яа-яёЁ-]", "", value)
        if value:
            cleaned.append("#" + value)
    return " ".join(cleaned)


def _frontmatter_tags(tags: list[str]) -> str:
    if not tags:
        return "[]"
    return "\n" + "\n".join(f"  - {tag}" for tag in tags)


def _unique_path(module_dir: Path, stem: str) -> Path:
    candidate = module_dir / f"{stem}.md"
    if not candidate.exists():
        return candidate
    index = 2
    while True:
        candidate = module_dir / f"{stem}-{index}.md"
        if not candidate.exists():
            return candidate
        index += 1


def _read_manifest(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    return data if isinstance(data, list) else []


def _write_manifest(module_dir: Path, artifact: WrittenArtifact, tags: list[str], source: str) -> None:
    manifest_path = module_dir / "manifest.json"
    manifest = _read_manifest(manifest_path)
    manifest.append(
        {
            "module_slug": artifact.module_slug,
            "title": artifact.title,
            "filename": artifact.path.name,
            "path": str(artifact.path),
            "created": artifact.created,
            "source": source,
            "tags": tags,
        }
    )
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")


def build_artifact_markdown(artifact: ArtifactInput) -> str:
    title = artifact.title.strip() or "Untitled artifact"
    content = artifact.content.strip() or "_Пустой output модуля._"
    source = artifact.source.replace('"', '\\"')
    tags = artifact.tags
    tag_line = _tag_line(tags)
    frontmatter_tags = _frontmatter_tags(tags)
    return f"""---
type: module-artifact
created: {artifact.created}
module: {artifact.module_slug}
source: "{source}"
tags:{frontmatter_tags}
---

# {title}

## Output

{content}

{tag_line}
""".rstrip() + "\n"


def write_artifact(artifact: ArtifactInput, root: Path = ROOT) -> WrittenArtifact:
    module_dir = root / "artifacts" / artifact.module_slug
    module_dir.mkdir(parents=True, exist_ok=True)
    stem = slugify(artifact.title, fallback="artifact")
    path = _unique_path(module_dir, stem)
    path.write_text(build_artifact_markdown(artifact), encoding="utf-8")
    written = WrittenArtifact(path=path, module_slug=artifact.module_slug, title=artifact.title, created=artifact.created)
    _write_manifest(module_dir, written, artifact.tags, artifact.source)
    return written
