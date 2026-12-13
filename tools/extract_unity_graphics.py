#!/usr/bin/env python3
"""Inventory and extract Texture2D and Sprite images from Unity bundles."""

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


def unique_target(directory: Path, stem: str, path_id: int) -> Path:
    target = directory / f"{safe_name(stem)}.png"
    if target.exists():
        target = directory / f"{safe_name(stem)}__{path_id}.png"
    return target


def write_png(image, target: Path) -> tuple[int, int, int, str]:
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, format="PNG")
    raw = target.read_bytes()
    return image.width, image.height, len(raw), hashlib.sha256(raw).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundles", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--sprites",
        action="store_true",
        help="Also render Sprite objects (can be numerous and redundant).",
    )
    args = parser.parse_args()

    rows: list[dict[str, object]] = []
    for bundle in args.bundles:
        env = UnityPy.load(str(bundle))
        counts = Counter(obj.type.name for obj in env.objects)
        print(f"{bundle.name}\tobjects={sum(counts.values())}\t{dict(counts)}")

        bundle_dir = args.output / bundle.stem
        wanted = {"Texture2D"}
        if args.sprites:
            wanted.add("Sprite")

        for obj in env.objects:
            if obj.type.name not in wanted:
                continue
            try:
                data = obj.parse_as_object()
                name = str(getattr(data, "m_Name", "unnamed"))
                image = data.image
                class_dir = bundle_dir / obj.type.name
                target = unique_target(class_dir, name, obj.path_id)
                width, height, size, sha256 = write_png(image, target)
                rows.append(
                    {
                        "bundle": bundle.name,
                        "class": obj.type.name,
                        "path_id": obj.path_id,
                        "name": name,
                        "width": width,
                        "height": height,
                        "filename": str(target.relative_to(args.output)),
                        "size": size,
                        "sha256": sha256,
                        "error": "",
                    }
                )
                print(
                    f"  {obj.type.name}\t{obj.path_id}\t{name!r}\t"
                    f"{width}x{height}\t{sha256[:12]}"
                )
            except Exception as exc:  # Keep inventorying if one texture is unusual.
                rows.append(
                    {
                        "bundle": bundle.name,
                        "class": obj.type.name,
                        "path_id": obj.path_id,
                        "name": "",
                        "width": "",
                        "height": "",
                        "filename": "",
                        "size": "",
                        "sha256": "",
                        "error": f"{type(exc).__name__}: {exc}",
                    }
                )
                print(f"  ERROR\t{obj.type.name}\t{obj.path_id}\t{exc}")

    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "graphics.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "bundle",
                "class",
                "path_id",
                "name",
                "width",
                "height",
                "filename",
                "size",
                "sha256",
                "error",
            ],
            delimiter="\t",
        )
        writer.writeheader()
        writer.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
