from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS_DIRNAME = "artifacts"
RUNTIME_DIRNAME = ".runtime"
SUPPORTED_ARTIFACT_SUFFIXES = {".md", ".txt", ".json"}
DEFAULT_TEMPLATE_BY_MODULE = {
    "startup_analyst": "startup-analysis",
    "competitive_intelligence_agent": "competitor-battlecard",
    "youtube_transcript_rag": "youtube-summary",
}
DEFAULT_TYPE_BY_MODULE = {
    "startup_analyst": "startup-analysis",
    "competitive_intelligence_agent": "competitor-battlecard",
    "youtube_transcript_rag": "youtube-summary",
}


def preferred_template_for_module(module_slug: str) -> str | None:
    return DEFAULT_TEMPLATE_BY_MODULE.get(module_slug)


def preferred_report_type_for_module(module_slug: str) -> str:
    return DEFAULT_TYPE_BY_MODULE.get(module_slug, "custom")


@dataclass(frozen=True)
class CollectedResult:
    module_slug: str
    title: str
    path: Path
    kind: str  # artifact | log
    modified_at: float
    size: int

    @property
    def modified_at_iso(self) -> str:
        return datetime.fromtimestamp(self.modified_at).isoformat(timespec="seconds")


def _result_from_artifact(path: Path, artifacts_dir: Path) -> CollectedResult | None:
    if path.name == "manifest.json":
        return None
    if path.suffix.lower() not in SUPPORTED_ARTIFACT_SUFFIXES or not path.is_file():
        return None
    relative = path.relative_to(artifacts_dir)
    if len(relative.parts) < 2:
        return None
    stat = path.stat()
    return CollectedResult(
        module_slug=relative.parts[0],
        title=path.stem,
        path=path,
        kind="artifact",
        modified_at=stat.st_mtime,
        size=stat.st_size,
    )


def _result_from_log(path: Path) -> CollectedResult | None:
    if not path.is_file() or path.suffix.lower() != ".log":
        return None
    stat = path.stat()
    return CollectedResult(
        module_slug=path.stem,
        title=f"{path.stem} runtime log",
        path=path,
        kind="log",
        modified_at=stat.st_mtime,
        size=stat.st_size,
    )


def collect_results(root: Path = ROOT) -> list[CollectedResult]:
    """Collect module outputs from artifacts/<module>/ and .runtime/*.log.

    Artifacts are intended for durable agent outputs. Runtime logs are a fallback
    so the dashboard can still offer the latest visible module output even before
    modules write explicit artifacts.
    """
    results: list[CollectedResult] = []
    artifacts_dir = root / ARTIFACTS_DIRNAME
    if artifacts_dir.exists():
        for path in artifacts_dir.rglob("*"):
            result = _result_from_artifact(path, artifacts_dir)
            if result:
                results.append(result)

    runtime_dir = root / RUNTIME_DIRNAME
    if runtime_dir.exists():
        for path in runtime_dir.glob("*.log"):
            result = _result_from_log(path)
            if result:
                results.append(result)

    return sorted(results, key=lambda r: (r.kind != "artifact", -r.modified_at, r.module_slug, r.title))


def latest_results_by_module(root: Path = ROOT) -> dict[str, CollectedResult]:
    latest: dict[str, CollectedResult] = {}
    for result in sorted(collect_results(root), key=lambda r: r.modified_at, reverse=True):
        if result.module_slug not in latest:
            latest[result.module_slug] = result
    return latest


def read_result_content(result: CollectedResult, max_chars: int = 12_000) -> str:
    text = result.path.read_text(encoding="utf-8", errors="ignore")
    if len(text) <= max_chars:
        return text
    if result.kind == "log":
        return text[-max_chars:]
    return text[:max_chars] + "\n\n<!-- truncated -->\n"


def result_to_dict(result: CollectedResult) -> dict[str, str | int | float]:
    return {
        "module_slug": result.module_slug,
        "title": result.title,
        "path": str(result.path),
        "kind": result.kind,
        "modified_at": result.modified_at,
        "modified_at_iso": result.modified_at_iso,
        "size": result.size,
    }
