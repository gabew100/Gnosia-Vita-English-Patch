#!/usr/bin/env python3
"""Print Unity Sprite packing metadata used to map localized atlases."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import UnityPy


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--contains", action="append", default=[])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    needles = [value.casefold() for value in args.contains]
    rows: list[dict[str, object]] = []
    env = UnityPy.load(str(args.bundle))
    for obj in env.objects:
        if obj.type.name != "Sprite":
            continue
        data = obj.parse_as_object()
        sprite_name = str(data.m_Name)
        texture_obj = data.m_RD.texture.deref()
        texture = texture_obj.parse_as_object()
        texture_name = str(texture.m_Name)
        if needles and not any(
            needle in sprite_name.casefold() or needle in texture_name.casefold()
            for needle in needles
        ):
            continue
        rect = data.m_Rect
        settings = int(data.m_RD.settingsRaw)
        row = {
            "sprite_path_id": obj.path_id,
            "sprite": sprite_name,
            "texture_path_id": texture_obj.path_id,
            "texture": texture_name,
            "texture_width": texture.m_Width,
            "texture_height": texture.m_Height,
            "x": rect.x,
            "y": rect.y,
            "width": rect.width,
            "height": rect.height,
            "settings_raw": settings,
            "packing_mode": (settings >> 1) & 1,
            "packing_rotation": (settings >> 2) & 0xF,
            "mesh_type": (settings >> 6) & 1,
        }
        rows.append(row)

    fields = list(rows[0]) if rows else ["sprite", "texture"]
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)
    print("\t".join(fields))
    for row in rows:
        print("\t".join(str(row[field]) for field in fields))
    print(f"sprites={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
