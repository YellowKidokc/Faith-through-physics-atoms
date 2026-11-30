"""CLI: validate yellow-pill frontmatter in markdown files."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from validators.pill_parser import PillValidationError, parse_pill


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Theophysics yellow pills.")
    parser.add_argument("path", type=Path, help="Markdown file or directory to validate")
    parser.add_argument("--fix-id", action="store_true", help="Mint missing ids and write them back")
    args = parser.parse_args(argv)

    paths: list[Path] = []
    if args.path.is_file():
        paths.append(args.path)
    elif args.path.is_dir():
        paths.extend(sorted(args.path.rglob("*.md")))
    else:
        print(f"ERROR: path not found: {args.path}", file=sys.stderr)
        return 1

    errors: list[str] = []
    for path in paths:
        try:
            parsed = parse_pill(path, fix_missing_id=args.fix_id)
            print(f"OK: {path} -> {type(parsed.pill.canon).__name__} {parsed.pill.canon.id}")
        except PillValidationError as exc:
            errors.append(str(exc))
            print(f"FAIL: {exc}")

    if errors:
        print(f"\n{len(errors)} file(s) failed validation.", file=sys.stderr)
        return 1
    print(f"\n{len(paths)} file(s) validated successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
