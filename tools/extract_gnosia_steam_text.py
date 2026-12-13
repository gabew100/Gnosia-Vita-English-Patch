#!/usr/bin/env python3
"""Extract Gnosia's JP/EN/ZH string tables from Unity MonoBehaviours."""

from __future__ import annotations

import argparse
import csv
import json
import struct
from dataclasses import dataclass
from pathlib import Path

import UnityPy


LANGUAGES = ("jp", "en", "zh")


@dataclass
class Reader:
    data: bytes
    pos: int = 0

    def align(self, boundary: int = 4) -> None:
        self.pos = (self.pos + boundary - 1) & ~(boundary - 1)

    def i32(self) -> int:
        if self.pos + 4 > len(self.data):
            raise ValueError(f"integer at 0x{self.pos:x} exceeds object size")
        value = struct.unpack_from("<i", self.data, self.pos)[0]
        self.pos += 4
        return value

    def string(self) -> str:
        size = self.i32()
        if size < 0 or self.pos + size > len(self.data):
            raise ValueError(f"invalid string size {size} at 0x{self.pos - 4:x}")
        raw = self.data[self.pos : self.pos + size]
        self.pos += size
        self.align()
        return raw.decode("utf-8")


def parse_text_object(raw: bytes) -> tuple[str, list[tuple[str, list[list[str]]]], int]:
    reader = Reader(raw)
    reader.pos += 12  # m_GameObject PPtr
    reader.pos += 1  # m_Enabled
    reader.align()
    reader.pos += 12  # m_Script PPtr
    object_name = reader.string()

    sheet_count = reader.i32()
    if not 0 <= sheet_count <= 100_000:
        raise ValueError(f"invalid sheet count {sheet_count}")

    sheets: list[tuple[str, list[list[str]]]] = []
    for _ in range(sheet_count):
        sheet_name = reader.string()
        entry_count = reader.i32()
        if not 0 <= entry_count <= 1_000_000:
            raise ValueError(f"invalid entry count {entry_count} in {sheet_name!r}")
        entries: list[list[str]] = []
        for _ in range(entry_count):
            language_count = reader.i32()
            if not 0 <= language_count <= 32:
                raise ValueError(
                    f"invalid language count {language_count} in {sheet_name!r}"
                )
            entries.append([reader.string() for _ in range(language_count)])
        sheets.append((sheet_name, entries))
    return object_name, sheets, reader.pos


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("sharedassets", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    env = UnityPy.load(str(args.sharedassets))
    args.output.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    inventory: list[dict[str, object]] = []

    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        head = obj.parse_monobehaviour_head()
        script = head.m_Script.deref_parse_as_object()
        class_name = script.m_ClassName
        if not (class_name.startswith("Entity_") and class_name.endswith("Text")):
            continue

        object_name, sheets, consumed = parse_text_object(obj.get_raw_data())
        if consumed != obj.byte_size:
            raise ValueError(
                f"{object_name}: parsed {consumed} of {obj.byte_size} bytes"
            )

        entry_total = sum(len(entries) for _, entries in sheets)
        inventory.append(
            {
                "path_id": obj.path_id,
                "object": object_name,
                "class": class_name,
                "size": obj.byte_size,
                "sheets": len(sheets),
                "entries": entry_total,
            }
        )
        print(
            f"{obj.path_id}\t{object_name}\t{len(sheets)} sheets\t"
            f"{entry_total} entries\t{obj.byte_size} bytes"
        )

        for sheet_index, (sheet_name, entries) in enumerate(sheets):
            for entry_index, texts in enumerate(entries):
                row: dict[str, object] = {
                    "path_id": obj.path_id,
                    "object": object_name,
                    "sheet_index": sheet_index,
                    "sheet": sheet_name,
                    "entry_index": entry_index,
                    "language_count": len(texts),
                }
                for index, language in enumerate(LANGUAGES):
                    row[language] = texts[index] if index < len(texts) else ""
                if len(texts) > len(LANGUAGES):
                    row["extra"] = json.dumps(texts[len(LANGUAGES) :], ensure_ascii=False)
                else:
                    row["extra"] = ""
                rows.append(row)

    inventory_fields = ["path_id", "object", "class", "size", "sheets", "entries"]
    with (args.output / "inventory.tsv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=inventory_fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(inventory)

    row_fields = [
        "path_id",
        "object",
        "sheet_index",
        "sheet",
        "entry_index",
        "language_count",
        "jp",
        "en",
        "zh",
        "extra",
    ]
    with (args.output / "steam_multilingual_text.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=row_fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    with (args.output / "steam_multilingual_text.jsonl").open(
        "w", encoding="utf-8"
    ) as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"wrote {len(inventory)} objects and {len(rows)} entries to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
