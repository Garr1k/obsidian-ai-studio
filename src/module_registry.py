from __future__ import annotations

import os
import shlex
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_REPO = ROOT / "vendor" / "Hands-On-AI-Engineering"
ROOT_ENV = ROOT / ".env"


@dataclass(frozen=True)
class LaunchModule:
    slug: str
    title: str
    relative_path: str
    runner: str  # gradio_pyproject | streamlit_requirements
    entrypoint: str
    default_port: int
    env_keys: tuple[str, ...]
    purpose: str

    @property
    def path(self) -> Path:
        return SOURCE_REPO / self.relative_path

    @property
    def env_example_path(self) -> Path:
        return self.path / ".env.example"


MODULES: tuple[LaunchModule, ...] = (
    LaunchModule(
        slug="startup_analyst",
        title="Startup Analyst",
        relative_path="ai_agents/startup_analyst",
        runner="gradio_pyproject",
        entrypoint="app.py",
        default_port=8611,
        env_keys=("OPENROUTER_API_KEY", "FIRECRAWL_API_KEY"),
        purpose="Due diligence по стартапу или компании: сайт → инвестиционный/рыночный отчёт.",
    ),
    LaunchModule(
        slug="competitive_intelligence_agent",
        title="Competitive Intelligence Agent",
        relative_path="ai_agents/competitive_intelligence_agent",
        runner="gradio_pyproject",
        entrypoint="main.py",
        default_port=8612,
        env_keys=("GEMINI_API_KEY", "TAVILY_API_KEY"),
        purpose="Battlecards и конкурентный анализ относительно твоего продукта/позиционирования.",
    ),
    LaunchModule(
        slug="youtube_transcript_rag",
        title="YouTube Transcript RAG",
        relative_path="rag_apps/youtube_transcript_rag",
        runner="streamlit_requirements",
        entrypoint="app.py",
        default_port=8613,
        env_keys=("MISTRAL_API_KEY",),
        purpose="YouTube URL → transcript/RAG → вопросы по видео и timestamp-aware ответы.",
    ),
)


def get_module(slug: str) -> LaunchModule:
    for module in MODULES:
        if module.slug == slug:
            return module
    known = ", ".join(m.slug for m in MODULES)
    raise KeyError(f"Unknown module {slug!r}. Known modules: {known}")


def _quote(value: str | Path) -> str:
    return shlex.quote(str(value).replace("\\", "/"))


def build_launch_command(module: LaunchModule, port: int | None = None) -> str:
    """Build a Git-Bash friendly launch command for a module."""
    selected_port = port or module.default_port
    module_path = module.path

    if module.runner == "gradio_pyproject":
        # Gradio apps in the source repo call demo.launch() directly. Gradio reads
        # GRADIO_SERVER_PORT/GRADIO_SERVER_NAME from environment variables.
        return (
            f"cd {_quote(module_path)} && "
            f"GRADIO_SERVER_NAME=127.0.0.1 GRADIO_SERVER_PORT={selected_port} "
            f"uv run --project {_quote(module_path)} python {shlex.quote(module.entrypoint)}"
        )

    if module.runner == "streamlit_requirements":
        requirements = module_path / "requirements.txt"
        return (
            f"cd {_quote(module_path)} && "
            f"uv run --with-requirements {_quote(requirements)} "
            f"streamlit run {shlex.quote(module.entrypoint)} "
            f"--server.headless true --server.address 127.0.0.1 --server.port {selected_port}"
        )

    raise ValueError(f"Unsupported runner: {module.runner}")


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip().lstrip("\ufeff")
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def missing_env_keys(module: LaunchModule, env_file: Path = ROOT_ENV) -> list[str]:
    file_values = parse_env_file(env_file)
    missing: list[str] = []
    for key in module.env_keys:
        value = os.environ.get(key) or file_values.get(key)
        if not value or value.startswith("your_") or value.startswith("tvly-your"):
            missing.append(key)
    return missing


def module_url(module: LaunchModule, port: int | None = None) -> str:
    return f"http://127.0.0.1:{port or module.default_port}"
