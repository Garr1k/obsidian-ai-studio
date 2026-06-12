import json
import subprocess
import sys
from pathlib import Path

from src.artifact_writer import ArtifactInput, artifact_env_for_module, write_artifact


def test_write_artifact_creates_standard_module_output(tmp_path: Path):
    artifact = write_artifact(
        ArtifactInput(
            module_slug="startup_analyst",
            title="Mistral Market Scan",
            content="Mistral has strong developer awareness.",
            source="manual test",
            tags=["market", "startup"],
        ),
        root=tmp_path,
    )

    assert artifact.path == tmp_path / "artifacts" / "startup_analyst" / "mistral-market-scan.md"
    assert artifact.path.exists()
    text = artifact.path.read_text(encoding="utf-8")
    assert "module: startup_analyst" in text
    assert "source: \"manual test\"" in text
    assert "# Mistral Market Scan" in text
    assert "Mistral has strong developer awareness." in text
    assert "#market #startup" in text

    manifest = json.loads((tmp_path / "artifacts" / "startup_analyst" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest[-1]["title"] == "Mistral Market Scan"
    assert manifest[-1]["filename"] == "mistral-market-scan.md"


def test_write_artifact_uses_unique_names(tmp_path: Path):
    first = write_artifact(ArtifactInput(module_slug="startup_analyst", title="Same", content="one"), root=tmp_path)
    second = write_artifact(ArtifactInput(module_slug="startup_analyst", title="Same", content="two"), root=tmp_path)

    assert first.path.name == "same.md"
    assert second.path.name == "same-2.md"


def test_artifact_env_for_module_exports_standard_paths(tmp_path: Path):
    env = artifact_env_for_module("youtube_transcript_rag", root=tmp_path)

    assert env["OAIS_ARTIFACTS_DIR"] == str(tmp_path / "artifacts")
    assert env["OAIS_MODULE_ARTIFACTS_DIR"] == str(tmp_path / "artifacts" / "youtube_transcript_rag")
    assert env["OAIS_MODULE_SLUG"] == "youtube_transcript_rag"


def test_write_artifact_cli_writes_from_stdin(tmp_path: Path):
    result = subprocess.run(
        [
            sys.executable,
            "scripts/write_artifact.py",
            "startup_analyst",
            "--title",
            "CLI Artifact",
            "--source",
            "stdin",
            "--tag",
            "cli",
            "--root",
            str(tmp_path),
        ],
        input="CLI output body",
        text=True,
        capture_output=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    path = Path(result.stdout.strip())
    assert path.exists()
    assert path.name == "cli-artifact.md"
    assert "CLI output body" in path.read_text(encoding="utf-8")
