import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import upload_packs as up


class Files(unittest.TestCase):
    def test_uploads_packs_manifests_and_report_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "es").mkdir()
            for name in ("es/manifest.json", "es/polingual-es.sqlite.zst", "es/deck.sqlite", "report.json", "notes.txt"):
                (root / name).write_bytes(b"x")
            self.assertEqual([n for _, n in up.files(root)], ["es/manifest.json", "es/polingual-es.sqlite.zst", "report.json"])

    def test_missing_key_stops(self):
        with self.assertRaises(SystemExit):
            up.main(["/nonexistent"])


if __name__ == "__main__":
    unittest.main()
