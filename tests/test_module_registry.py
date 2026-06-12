from pathlib import Path

from src.module_registry import (
    MODULES,
    build_launch_command,
    get_module,
    missing_env_keys,
)


def test_registry_contains_v02_modules():
    assert {m.slug for m in MODULES} >= {
        "startup_analyst",
        "competitive_intelligence_agent",
        "youtube_transcript_rag",
    }


def test_startup_launch_command_uses_uv_project_and_port():
    module = get_module("startup_analyst")
    command = build_launch_command(module, port=8611)

    assert "uv run" in command
    assert "--project" in command
    assert "ai_agents/startup_analyst" in command.replace("\\", "/")
    assert "GRADIO_SERVER_PORT=8611" in command
    assert "8611" in command


def test_youtube_launch_command_uses_streamlit_and_requirements():
    module = get_module("youtube_transcript_rag")
    command = build_launch_command(module, port=8613)

    assert "uv run" in command
    assert "--with-requirements" in command
    assert "requirements.txt" in command
    assert "streamlit run app.py" in command
    assert "8613" in command


def test_missing_env_keys_reads_root_env_file(tmp_path: Path):
    module = get_module("competitive_intelligence_agent")
    env_file = tmp_path / ".env"
    env_file.write_text("GEMINI_API_KEY=ok\n", encoding="utf-8")

    assert missing_env_keys(module, env_file) == ["TAVILY_API_KEY"]
