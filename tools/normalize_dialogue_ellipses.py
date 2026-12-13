"""Normalize display ellipses, including literals omitted by the Japanese scanner."""
from __future__ import annotations
import bisect
import re

ELLIPSIS_RUN = re.compile(r"[\u2026\u22ef\u2025]+")
# These short literals carry no wording to translate. They may be complete
# dialogue records (|N) or reusable pause fragments. Do not match the font's
# glyph inventory, debug text, or arbitrary Japanese/engine strings.
PAUSE_LITERAL = re.compile(r"(?:\{[0-9]+\}|[\u2026\u22ef\u2025.!? \t\r\n])+(?:\|[0-9]+)?\Z")


def normalize(text: str) -> str:
    """One contiguous Unicode ellipsis run becomes three baseline periods."""
    return ELLIPSIS_RUN.sub("...", text)


def discover_pause_rows(original: bytes, reference_offsets: set[int], known_offsets: set[int]):
    """Find NUL-delimited, relocated pause/name literals absent from mapping.

    Require a literal boundary and reject aliases into its interior before
    handing it to the ordinary relocatable-string allocator.
    """
    ordered = sorted(reference_offsets)
    result = []
    for start in ordered:
        if start in known_offsets or start <= 0 or start >= len(original) or original[start - 1] != 0:
            continue
        end = original.find(b"\0", start, min(len(original), start + 257))
        if end < 0:
            continue
        raw = original[start:end]
        if not any(char.encode("utf8") in raw for char in "…⋯‥"):
            continue
        try:
            source = raw.decode("utf8")
        except UnicodeDecodeError:
            continue
        if not PAUSE_LITERAL.fullmatch(source):
            continue
        index = bisect.bisect_right(ordered, start)
        if index < len(ordered) and ordered[index] < end + 1:
            raise ValueError(f"ellipsis literal at 0x{start:08x} has an interior relocation")
        body = re.sub(r"\|[0-9]+$", "", source)
        result.append({"offset_hex": f"0x{start:08x}", "offset_decimal": start,
            "vita": source, "context_object": "", "refined_status": "punctuation_normalized",
            "selected_english": normalize(body)})
    return result
