import unittest

from tools.normalize_dialogue_ellipses import discover_pause_rows, normalize


class EllipsesTests(unittest.TestCase):
    def test_normalizes_contiguous_runs_without_touching_plain_text(self):
        self.assertEqual(normalize("A\u2026\u22ef B..."), "A... B...")
        self.assertEqual(normalize("A. B?"), "A. B?")

    def test_discovers_a_synthetic_pause_with_a_control_suffix(self):
        raw = "\x00\u2026|2\x00other text\x00".encode("utf-8")
        rows = discover_pause_rows(raw, {1}, set())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["selected_english"], "...")

    def test_keeps_already_mapped_offsets_out(self):
        self.assertEqual(discover_pause_rows("\x00\u2026\x00".encode("utf-8"), {1}, {1}), [])

    def test_rejects_a_relocation_pointing_inside_the_literal(self):
        with self.assertRaisesRegex(ValueError, "interior relocation"):
            discover_pause_rows("\x00\u2026\x00".encode("utf-8"), {1, 2}, set())
