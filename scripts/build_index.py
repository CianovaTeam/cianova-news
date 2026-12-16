#!/usr/bin/env python3
"""Regenerate ``news.json`` from the Markdown documents in ``news/``.

Usage:
    python scripts/build_index.py            # write news.json
    python scripts/build_index.py --check    # exit 1 if news.json is stale
"""
from __future__ import annotations

import argparse
import json
import sys

from common import INDEX_PATH, build_index, dump_index, load_index


def write_if_changed(index: dict, path: str = INDEX_PATH) -> bool:
    """Write ``index`` only if its schema/items differ from the current file.

    Preserves ``generated_at`` and returns False when the content is unchanged,
    so scheduled bots do not commit timestamp-only index updates.
    """
    try:
        current = load_index(path)
    except (FileNotFoundError, ValueError, OSError):
        current = None
    if (
        isinstance(current, dict)
        and current.get("schema") == index.get("schema")
        and current.get("items") == index.get("items")
        and "generated_at" in current
    ):
        return False
    dump_index(index, path)
    return True


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="no escribir, solo validar")
    args = parser.parse_args(argv)

    index = build_index()

    if args.check:
        try:
            current = load_index(INDEX_PATH)
        except FileNotFoundError:
            print("news.json no existe; ejecuta scripts/build_index.py", file=sys.stderr)
            return 1
        if current.get("schema") != index.get("schema") or current.get("items") != index.get("items"):
            print(
                "news.json está desactualizado; ejecuta scripts/build_index.py",
                file=sys.stderr,
            )
            return 1
        print(f"news.json al día ({index['count']} noticias)")
        return 0

    # Idempotente: si el contenido no cambió, conserva generated_at y no
    # reescribe el archivo. Así los bots no hacen commits con solo un timestamp.
    if write_if_changed(index):
        print(f"news.json generado con {index['count']} noticias")
    else:
        print(f"news.json sin cambios ({index['count']} noticias)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
