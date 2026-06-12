from pathlib import Path
import os


def save_youtube_rag_output(final_report: str, title: str = "youtube-summary") -> Path:
    """Drop-in helper for youtube_transcript_rag outputs."""
    out_dir = Path(os.environ.get("OAIS_MODULE_ARTIFACTS_DIR", "artifacts/youtube_transcript_rag"))
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_title = title.lower().replace(" ", "-")
    path = out_dir / f"{safe_title}.md"
    path.write_text(final_report, encoding="utf-8")
    return path
