"""CLI: ``python -m seo_schema_pro generate|validate|list``."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import to_graph, to_html_snippet, to_json
from .generators import GENERATORS, generate, generate_bulk
from .validators import validate_schema


def _read_json(path: str | None):
    text = Path(path).read_text(encoding="utf-8") if path else sys.stdin.read()
    return json.loads(text)


def _emit(schema, html: bool, output: str | None) -> None:
    text = to_html_snippet(schema) if html else to_json(schema)
    if output:
        Path(output).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {output}")
    else:
        print(text)


def cmd_list(args) -> int:
    if args.json:
        print(to_json(sorted(GENERATORS)))
    else:
        print("Supported schema types:")
        for name in GENERATORS:
            print(f"  - {name}")
    return 0


def cmd_generate(args) -> int:
    if args.bulk:
        schemas = generate_bulk(_read_json(args.input))
        result = to_graph(schemas) if args.graph else schemas
    else:
        fields = {}
        if args.input:
            data = _read_json(args.input)
            fields = data.get("fields", data) if isinstance(data, dict) else {}
            if not args.type and isinstance(data, dict):
                args.type = data.get("type")
        # Convenience flags override file fields.
        for flag, key in (("name", "name"), ("url", "url"),
                          ("description", "description")):
            if getattr(args, flag):
                fields[key] = getattr(args, flag)
        if not args.type:
            print("error: --type is required (or provide it in --input)",
                  file=sys.stderr)
            return 2
        result = generate(args.type, fields)
    check = validate_schema(result)
    for warning in check.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if not check.is_valid:
        for error in check.errors:
            print(f"error: {error}", file=sys.stderr)
        if not args.force:
            return 1
    _emit(result, args.html, args.output)
    return 0


def cmd_validate(args) -> int:
    schema = _read_json(args.input)
    result = validate_schema(schema)
    if args.json:
        print(to_json(result.to_dict()))
    else:
        for error in result.errors:
            print(f"ERROR: {error}")
        for warning in result.warnings:
            print(f"WARNING: {warning}")
        print("VALID" if result.is_valid else "INVALID")
    return 0 if result.is_valid else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="seo-schema-pro",
        description="Generate and validate Schema.org JSON-LD (zero dependencies).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List supported schema types")
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_gen = sub.add_parser("generate", help="Generate JSON-LD schema")
    p_gen.add_argument("--type", help="Schema type, e.g. Organization, FAQPage")
    p_gen.add_argument("--input", help="JSON file with fields (or bulk config)")
    p_gen.add_argument("--bulk", action="store_true",
                       help="Treat --input as a bulk config (list of schemas)")
    p_gen.add_argument("--graph", action="store_true",
                       help="Combine bulk output into one @graph document")
    p_gen.add_argument("--name")
    p_gen.add_argument("--url")
    p_gen.add_argument("--description")
    p_gen.add_argument("--html", action="store_true",
                       help="Output a <script type=\"application/ld+json\"> snippet")
    p_gen.add_argument("--output", help="Write to file instead of stdout")
    p_gen.add_argument("--force", action="store_true",
                       help="Emit output even if validation fails")
    p_gen.set_defaults(func=cmd_generate)

    p_val = sub.add_parser("validate", help="Validate a JSON-LD file (or stdin)")
    p_val.add_argument("--input", help="JSON file to validate (default: stdin)")
    p_val.add_argument("--json", action="store_true")
    p_val.set_defaults(func=cmd_validate)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
