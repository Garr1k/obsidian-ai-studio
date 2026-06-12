from pathlib import Path
import os


def save_startup_analyst_output(final_report: str, title: str = "startup-analysis") -> Path:
    """Drop-in helper for startup_analyst outputs.

    Use inside the module after the final report is generated.
    The launcher sets OAIS_MODULE_ARTIFACTS_DIR automatically.
    """
    out_dir = Path(os.environ.get("OAIS_MODULE_ARTIFACTS_DIR", "artifacts/startup_analyst"))
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_title = title.lower().replace(" ", "-")
    path = out_dir / f"{safe_title}.md"
    path.write_text(final_report, encoding="utf-8")
    return path
