from pathlib import Path
import os


def save_competitive_intelligence_output(final_report: str, title: str = "competitor-battlecard") -> Path:
    """Drop-in helper for competitive_intelligence_agent outputs."""
    out_dir = Path(os.environ.get("OAIS_MODULE_ARTIFACTS_DIR", "artifacts/competitive_intelligence_agent"))
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_title = title.lower().replace(" ", "-")
    path = out_dir / f"{safe_title}.md"
    path.write_text(final_report, encoding="utf-8")
    return path
