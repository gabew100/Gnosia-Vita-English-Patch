#!/usr/bin/env python3
"""Inventory and extract TextAsset objects from Unity asset bundles."""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
from collections import Counter
from pathlib import Path

import UnityPy


def safe_name(value: str) -> str:
    value = value.replace("\\", "_").replace("/", "_").strip()
    return re.sub(r"[^A-Za-z0-9._ -]+", "_", value) or "unnamed"


def read_textasset(obj) -> tuple[str, bytes]:
    data = obj.parse_as_object()
    name = str(getattr(data, "m_Name", "unnamed"))
    script = getattr(data, "m_Script", "")
    if isinstance(script, bytes):
        raw = script
    else:
        raw = str(script).encode("utf-8", "surrogateescape")
    return name, raw


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundles", nargs="+", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    rows: list[dict[str, object]] = []
    for bundle in args.bundles:
        env = UnityPy.load(str(bundle))
        counts = Counter(obj.type.name for obj in env.objects)
        print(f"{bundle.name}\tobjects={sum(counts.values())}\t{dict(counts)}")

        seen: Counter[str] = Counter()
        for obj in env.objects:
            if obj.type.name != "TextAsset":
                continue
            name, raw = read_textasset(obj)
            seen[name] += 1
            suffix = "" if seen[name] == 1 else f"__{seen[name]}"
            filename = f"{safe_name(name)}{suffix}.bin"
            sha256 = hashlib.sha256(raw).hexdigest()
            rows.append(
                {
                    "bundle": bundle.name,
                    "path_id": obj.path_id,
                    "name": name,
                    "filename": filename,
                    "size": len(raw),
                    "sha256": sha256,
                }
            )
            print(
                f"  TextAsset\t{obj.path_id}\t{name!r}\t{len(raw)} bytes\t{sha256[:12]}"
            )
            if args.output:
                target = args.output / bundle.stem / filename
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(raw)

    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        with (args.output / "textassets.tsv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=["bundle", "path_id", "name", "filename", "size", "sha256"],
                delimiter="\t",
            )
            writer.writeheader()
            writer.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
