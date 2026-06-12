from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.obsidian_exporter import DEFAULT_NOTES_DIR, ReportInput, export_report
from src.result_collector import (
    collect_results,
    latest_results_by_module,
    preferred_report_type_for_module,
    preferred_template_for_module,
    read_result_content,
    result_to_dict,
)


def print_results(root: Path, as_json: bool = False) -> None:
    results = collect_results(root=root)
    if as_json:
        print(json.dumps([result_to_dict(r) for r in results], ensure_ascii=False, indent=2))
        return
    if not results:
        print("No collected results found.")
        return
    for result in results:
        print(f"{result.module_slug:34} {result.kind:8} {result.modified_at_iso} {result.path}")


def show_latest(root: Path, module_slug: str, max_chars: int) -> None:
    latest = latest_results_by_module(root=root)
    if module_slug not in latest:
        raise SystemExit(f"No collected result for module: {module_slug}")
    print(read_result_content(latest[module_slug], max_chars=max_chars))


def export_latest(root: Path, notes_dir: Path, module_slug: str, template: str | None, report_type: str | None, max_chars: int) -> None:
    latest = latest_results_by_module(root=root)
    if module_slug not in latest:
        raise SystemExit(f"No collected result for module: {module_slug}")
    result = latest[module_slug]
    selected_template = template or preferred_template_for_module(module_slug)
    selected_type = report_type or preferred_report_type_for_module(module_slug)
    content = read_result_content(result, max_chars=max_chars)
    report = ReportInput(
        title=f"{result.title} — {module_slug}",
        module_slug=module_slug,
        report_type=selected_type,
        source=str(result.path),
        content=content,
        tags=["auto-collected", result.kind],
        template=selected_template,
    )
    path = export_report(report, notes_dir=notes_dir)
    print(path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect latest module outputs/logs for Obsidian AI Studio")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list")
    p_list.add_argument("--root", type=Path, default=ROOT)
    p_list.add_argument("--json", action="store_true")

    p_show = sub.add_parser("show-latest")
    p_show.add_argument("module_slug")
    p_show.add_argument("--root", type=Path, default=ROOT)
    p_show.add_argument("--max-chars", type=int, default=12_000)

    p_export = sub.add_parser("export-latest")
    p_export.add_argument("module_slug")
    p_export.add_argument("--root", type=Path, default=ROOT)
    p_export.add_argument("--notes-dir", type=Path, default=DEFAULT_NOTES_DIR)
    p_export.add_argument("--template")
    p_export.add_argument("--type", dest="report_type")
    p_export.add_argument("--max-chars", type=int, default=12_000)

    args = parser.parse_args()
    if args.cmd == "list":
        print_results(args.root, as_json=args.json)
    elif args.cmd == "show-latest":
        show_latest(args.root, args.module_slug, args.max_chars)
    elif args.cmd == "export-latest":
        export_latest(args.root, args.notes_dir, args.module_slug, args.template, args.report_type, args.max_chars)


if __name__ == "__main__":
    main()
