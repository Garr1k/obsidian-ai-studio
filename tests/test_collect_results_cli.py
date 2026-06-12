import json
import subprocess
import sys
from pathlib import Path


def test_collect_results_cli_lists_json_and_exports(tmp_path: Path):
    artifact = tmp_path / "artifacts" / "startup_analyst" / "result.md"
    artifact.parent.mkdir(parents=True)
    artifact.write_text("Startup analyst output", encoding="utf-8")

    list_result = subprocess.run(
        [sys.executable, "scripts/collect_results.py", "list", "--root", str(tmp_path), "--json"],
        text=True,
        capture_output=True,
        timeout=30,
    )

    assert list_result.returncode == 0, list_result.stderr
    payload = json.loads(list_result.stdout)
    assert payload[0]["module_slug"] == "startup_analyst"
    assert payload[0]["kind"] == "artifact"

    export_result = subprocess.run(
        [
            sys.executable,
            "scripts/collect_results.py",
            "export-latest",
            "startup_analyst",
            "--root",
            str(tmp_path),
            "--notes-dir",
            str(tmp_path / "notes"),
            "--template",
            "startup-analysis",
        ],
        text=True,
        capture_output=True,
        timeout=30,
    )

    assert export_result.returncode == 0, export_result.stderr
    exported = Path(export_result.stdout.strip())
    assert exported.exists()
    text = exported.read_text(encoding="utf-8")
    assert "Startup analyst output" in text
    assert "template: startup-analysis" in text
