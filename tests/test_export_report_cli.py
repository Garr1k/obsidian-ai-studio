import subprocess
import sys
from pathlib import Path


def test_export_report_cli_accepts_template(tmp_path: Path):
    content_file = tmp_path / "agent-output.md"
    content_file.write_text("The market is attractive but crowded.", encoding="utf-8")

    result = subprocess.run(
        [
            sys.executable,
            "scripts/export_report.py",
            "--title",
            "CLI Template Export",
            "--module",
            "startup_analyst",
            "--type",
            "startup-analysis",
            "--source",
            "CLI test",
            "--template",
            "startup-analysis",
            "--content-file",
            str(content_file),
            "--notes-dir",
            str(tmp_path),
        ],
        text=True,
        capture_output=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    exported = Path(result.stdout.strip())
    assert exported.exists()
    text = exported.read_text(encoding="utf-8")
    assert "template: startup-analysis" in text
    assert "## Market Opportunity" in text
    assert "The market is attractive but crowded." in text
