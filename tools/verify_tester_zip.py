"""Read-only identity and layout check for the Gnosia v0.55-rc1 tester ZIP."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import stat
import zipfile

RELEASE_NAME = "Gnosia-English-v0.55-rc1-ux0.zip"
SHA256 = "cd31690f544a3f1623afd0391ed18ab9173f71fae68f296aaaed001147bae01d"
ZIP_SIZE = 22_886_446
PREFIX = "rePatch/PCSG01277/"
CORE_FILES = {"eboot.bin", "self_auth.bin", "game_data/resources.lua"}
EXPECTED_IMAGE_COUNT = 85


def verify_layout(archive: zipfile.ZipFile, image_count: int) -> int:
    names: set[str] = set()
    folded: set[str] = set()
    for info in archive.infolist():
        name = info.filename
        if info.orig_filename != name or not name.startswith(PREFIX) or "\\" in name:
            raise ValueError("unexpected path outside the rePatch overlay")
        relative = name[len(PREFIX):]
        if any(part in {"", ".", ".."} or ":" in part for part in relative.split("/")):
            raise ValueError("invalid overlay path")
        if stat.S_IFMT(info.external_attr >> 16) not in {0, stat.S_IFREG}:
            raise ValueError("overlay contains a link or special entry")
        if info.flag_bits & 1:
            raise ValueError("encrypted entry")
        casefolded = relative.casefold()
        if casefolded in folded:
            raise ValueError("duplicate or case-colliding overlay path")
        folded.add(casefolded)
        names.add(relative)
    if not CORE_FILES <= names:
        raise ValueError("missing required overlay files")
    images = names - CORE_FILES
    if len(images) != image_count or any(
        not name.startswith("game_data/image/") or not name.endswith(".png")
        or name.count("/") != 2 for name in images
    ):
        raise ValueError("unexpected overlay image layout")
    return len(names)


def verify(path: Path) -> int:
    with path.open("rb") as handle:
        data = handle.read(ZIP_SIZE + 1)
    if len(data) != ZIP_SIZE or hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"not a byte-for-byte match for {RELEASE_NAME}")
    import io
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        count = verify_layout(archive, EXPECTED_IMAGE_COUNT)
        if archive.testzip() is not None:
            raise ValueError("archive integrity check failed")
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    args = parser.parse_args()
    try:
        count = verify(args.zip)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        parser.exit(1, f"FAIL: {error}\n")
    print(f"PASS: {RELEASE_NAME} matches SHA-256; {count} overlay files verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
