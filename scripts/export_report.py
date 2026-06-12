from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.obsidian_exporter import DEFAULT_NOTES_DIR, ReportInput, export_report
from src.report_templates import list_templates


def read_content(args: argparse.Namespace) -> str:
    if args.content_file:
        return Path(args.content_file).read_text(encoding="utf-8")
    if args.content:
        return args.content
    if not sys.stdin.isatty():
        return sys.stdin.read()
    raise SystemExit("Provide --content, --content-file, or pipe Markdown via stdin.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Export an AI agent result to Obsidian Markdown")
    parser.add_argument("--title", required=True)
    parser.add_argument("--module", required=True, dest="module_slug")
    parser.add_argument("--type", required=True, dest="report_type")
    parser.add_argument("--source", default="manual paste")
    parser.add_argument("--tag", action="append", default=[])
    parser.add_argument("--template", choices=[t.slug for t in list_templates()])
    parser.add_argument("--content")
    parser.add_argument("--content-file")
    parser.add_argument("--notes-dir", default=str(DEFAULT_NOTES_DIR))
    args = parser.parse_args()

    report = ReportInput(
        title=args.title,
        module_slug=args.module_slug,
        report_type=args.report_type,
        source=args.source,
        content=read_content(args),
        tags=args.tag,
        template=args.template,
    )
    path = export_report(report, notes_dir=Path(args.notes_dir))
    print(path)


if __name__ == "__main__":
    main()
