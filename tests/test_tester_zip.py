import io
from pathlib import Path
import stat
import tempfile
import unittest
import warnings
import zipfile

from tools.verify_tester_zip import CORE_FILES, PREFIX, verify, verify_layout


def check(entries, image_count=1):
    buffer = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(buffer, "w") as archive:
            for name in entries:
                archive.writestr(name, b"synthetic fixture")
    with zipfile.ZipFile(buffer) as archive:
        return verify_layout(archive, image_count)


class TesterZipTests(unittest.TestCase):
    def setUp(self):
        self.entries = [PREFIX + name for name in sorted(CORE_FILES)]
        self.entries.append(PREFIX + "game_data/image/test.png")

    def test_accepts_exact_synthetic_overlay(self):
        self.assertEqual(check(self.entries), 4)

    def test_rejects_missing_file(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            check(self.entries[1:])

    def test_rejects_extra_image(self):
        with self.assertRaisesRegex(ValueError, "image layout"):
            check(self.entries + [PREFIX + "game_data/image/extra.png"])

    def test_rejects_path_traversal(self):
        with self.assertRaisesRegex(ValueError, "invalid overlay path"):
            check(self.entries + [PREFIX + "../outside"])

    def test_rejects_absolute_path(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            check(self.entries + ["/outside"])

    def test_rejects_case_collision(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            check(self.entries + [PREFIX + "game_data/image/TEST.png"])

    def test_rejects_symbolic_link(self):
        symlink = zipfile.ZipInfo(PREFIX + "link")
        symlink.create_system = 3
        symlink.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaisesRegex(ValueError, "link"):
            check(self.entries + [symlink])

    def test_rejects_unrecognized_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "not-the-build.zip"
            path.write_bytes(b"fake")
            with self.assertRaisesRegex(ValueError, "byte-for-byte"):
                verify(path)
