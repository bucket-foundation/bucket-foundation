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
        self.assertEqual(fetch.crossref_licences(msg, "2026-11-29", "cc-by-nc"), ["cc-by-nc"])
        self.assertEqual(fetch.crossref_licences({"license": [{**msg["license"][0], "content-version": "vor"}, {**msg["license"][1], "content-version": "vor"}]}, "2026-11-29"), ["cc-by-nc", "cc-by"])

    def test_a_licence_for_the_accepted_manuscript_or_text_mining_does_not_confirm(self):
        for version in ("am", "tdm", "other"):
            msg = {"license": [{"URL": "https://creativecommons.org/licenses/by/4.0/", "content-version": version}]}
            self.assertEqual(fetch.crossref_licences(msg, "2026-11-29"), [], version)

    def test_a_licence_for_the_version_of_record_or_unspecified_confirms(self):
        for version in ("vor", "unspecified", None):
            lic = {"URL": "https://creativecommons.org/licenses/by/4.0/"}
            if version:
                lic["content-version"] = version
            self.assertEqual(fetch.crossref_licences({"license": [lic]}, "2026-11-29", "cc-by"), ["cc-by"], version)

    def test_an_unspecified_version_confirms_only_when_openalex_reports_the_same_licence(self):
        msg = {"license": [{"URL": "https://creativecommons.org/licenses/by/4.0/", "content-version": "unspecified"}]}
        self.assertEqual(fetch.crossref_licences(msg, "2026-11-29", "cc-by"), ["cc-by"])
        self.assertEqual(fetch.crossref_licences(msg, "2026-11-29", "cc-by-sa"), [])
        self.assertEqual(fetch.crossref_licences(msg, "2026-11-29", None), [])

    def test_a_version_of_record_licence_needs_no_corroboration(self):
        msg = {"license": [{"URL": "https://creativecommons.org/licenses/by/4.0/", "content-version": "vor"}]}
        self.assertEqual(fetch.crossref_licences(msg, "2026-11-29", None), ["cc-by"])

    def test_a_licence_that_starts_later_does_not_confirm(self):
        lic = {"URL": "https://creativecommons.org/licenses/by/4.0/", "content-version": "vor", "start": {"date-time": "2027-01-01T00:00:00Z"}}
        self.assertEqual(fetch.crossref_licences({"license": [lic]}, "2026-11-29"), [])
        lic["start"]["date-time"] = "2026-11-29T00:00:00Z"
        self.assertEqual(fetch.crossref_licences({"license": [lic]}, "2026-11-29"), ["cc-by"])

    def test_apply_marks_an_unconfirmed_open_label_and_keeps_the_recorded_one(self):
        import tempfile

        got = {"text": "x" * 120, "source": "https://openalex.org/W1", "licence": "cc-by", "confirmed": False}
        with tempfile.TemporaryDirectory() as tmp:
            out = fetch.apply({"id": "w", "abstract": None}, got, Path(tmp))
        self.assertIsNone(out["abstract"])
        self.assertEqual(out["abstract_licence"], "unconfirmed")
        self.assertEqual(out["abstract_licence_recorded"], "cc-by")
        self.assertFalse(out["abstract_redistributable"])


if __name__ == "__main__":
    unittest.main()
