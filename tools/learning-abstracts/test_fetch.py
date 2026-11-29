import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fetch


class RedistributableChecks(unittest.TestCase):
    def test_only_confirmed_open_licences_keep_text(self):
        for licence in ("cc-by", "cc-by-sa", "cc0", "public-domain"):
            self.assertTrue(fetch.redistributable(licence, True), licence)
            self.assertFalse(fetch.redistributable(licence, False), licence)

    def test_non_commercial_and_no_derivative_licences_never_keep_text(self):
        for licence in ("cc-by-nc", "cc-by-nc-sa", "cc-by-nd", "cc-by-nc-nd", "other-oa", "cc", None):
            self.assertFalse(fetch.redistributable(licence, True), licence)

    def test_apply_stores_hash_and_source_only_for_a_non_commercial_work(self):
        import tempfile

        got = {"text": "x" * 120, "source": "https://openalex.org/W1", "licence": "cc-by-nc", "confirmed": True}
        with tempfile.TemporaryDirectory() as tmp:
            out = fetch.apply({"id": "w", "abstract": None}, got, Path(tmp))
        self.assertIsNone(out["abstract"])
        self.assertFalse(out["abstract_redistributable"])
        self.assertEqual(out["abstract_source"], "https://openalex.org/W1")

    def test_crossref_licences_lists_every_creative_commons_url(self):
        msg = {"license": [{"URL": "https://creativecommons.org/licenses/by-nc/4.0/"}, {"URL": "https://creativecommons.org/licenses/by/4.0/"}, {"URL": "https://publisher.example/terms"}]}
        self.assertEqual(fetch.crossref_licences(msg), ["cc-by-nc", "cc-by"])


if __name__ == "__main__":
    unittest.main()
