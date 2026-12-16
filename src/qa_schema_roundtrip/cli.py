"""CLI for qa-schema-roundtrip."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import check_all_formats


def build_parser():
    p = argparse.ArgumentParser(
        prog="qa-schema-roundtrip", description="Verify round-trip invariants for a JSON value."
    )
    p.add_argument(
        "value", nargs="?", default="-", type=Path, help="JSON file with the value (or - for stdin)"
    )
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if str(args.value) == "-" else args.value.read_text(encoding="utf-8")
        )
        value = json.loads(text)
        results = check_all_formats(value)
        ok = all(r["ok"] for r in results.values())
        report = {"ok": ok, "formats": results}
        print(
            json.dumps(report, indent=2, default=str)
            if args.json
            else f"ok={ok} formats={list(results)}"
        )
        return 0 if ok else 1
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
