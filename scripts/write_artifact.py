from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.artifact_writer import ArtifactInput, write_artifact


def read_content(args: argparse.Namespace) -> str:
    if args.content_file:
        return Path(args.content_file).read_text(encoding="utf-8")
    if args.content:
        return args.content
    if not sys.stdin.isatty():
        return sys.stdin.read()
    raise SystemExit("Provide --content, --content-file, or pipe module output via stdin.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Write a standardized Obsidian AI Studio module artifact")
    parser.add_argument("module_slug")
    parser.add_argument("--title", required=True)
    parser.add_argument("--source", default="module output")
    parser.add_argument("--tag", action="append", default=[])
    parser.add_argument("--content")
    parser.add_argument("--content-file")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()

    artifact = ArtifactInput(
        module_slug=args.module_slug,
        title=args.title,
        content=read_content(args),
        source=args.source,
        tags=args.tag,
    )
    written = write_artifact(artifact, root=args.root)
    print(written.path)


if __name__ == "__main__":
    main()
