import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("audit", Path(__file__).with_name("opensources-libretexts-page-audit.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

PAGE = 'data-tags="[ &quot;showtoc:yes&quot;, &quot;license:ccbyncsa&quot;, &quot;licenseversion:40&quot; ]"'


class PageLicenceTest(unittest.TestCase):
    def test_parses_tag_and_version(self):
        self.assertEqual(audit.parse_page_licence(PAGE), ("CC-BY-NC-SA", "4.0"))

    def test_missing_tag(self):
        self.assertEqual(audit.parse_page_licence("<html></html>"), (None, None))

    def test_unknown_tag_is_unclear(self):
        self.assertEqual(audit.parse_page_licence("&quot;license:weird&quot;")[0], "unclear")

    def test_nc_page_makes_row_unusable(self):
        row = {"licence": "CC-BY", "licenceUrl": "x", "usable": True}
        audit.apply_page_licence(row, "CC-BY-NC-SA", "4.0", "2026-11-28")
        self.assertFalse(row["usable"])
        self.assertEqual(row["licenceFromIndex"], "CC-BY")
        self.assertEqual(row["licenceUrl"], "https://creativecommons.org/licenses/by-nc-sa/4.0/")
        self.assertEqual(row["licenceCheckedOnPage"], "2026-11-28")

    def test_same_licence_keeps_origin_unset(self):
        row = {"licence": "CC-BY", "licenceUrl": "x", "usable": True}
        audit.apply_page_licence(row, "CC-BY", "4.0", "2026-11-28")
        self.assertNotIn("licenceFromIndex", row)
        self.assertTrue(row["usable"])


if __name__ == "__main__":
    unittest.main()
