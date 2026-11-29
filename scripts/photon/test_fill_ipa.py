import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fill_ipa import edit_distance, normalize
from fill_ipa_kaikki import first_ipa, replace_llm, variants


def test_normalize_drops_stress_brackets_and_alternates():
    assert normalize("/ˈpe.ro/, /ˈpe.ɾo/") == "pero"
    assert normalize("[ɡato]") == "gato"


def test_edit_distance_counts_phone_edits():
    assert edit_distance(list("pero"), list("pero")) == 0
    assert edit_distance(["p", "e", "r", "o"], ["p", "e", "ɾ", "o"]) == 1
    assert edit_distance([], list("ab")) == 2


def test_variants_strip_edges_and_case():
    assert variants("Nein.") == ["Nein.", "Nein", "nein"]


def test_first_ipa_keeps_one_transcription():
    assert first_ipa("/das/, /dɑs/") == "/das/"


def test_llm_rows_take_wiktionary_or_drop():
    rows = [["a", "de", "Nein", "", "", "/x/", "", 0, 0, "llm"], ["b", "de", "Zzz", "", "", "/y/", "", 0, 0, "llm"]]
    stats = replace_llm(rows, {"de": lambda w: "/naɪ̯n/" if w == "Nein" else None})
    assert rows[0][5] == "/naɪ̯n/" and rows[0][9] == "wiktionary"
    assert rows[1][5] is None and rows[1][9] is None
    assert stats == {"de": {"wiktionary": 1, "dropped": 1}}


def test_manifest_matches_shipped_file():
    import gzip
    import hashlib
    import json

    from fill_ipa import MANIFEST, SHIPPED, load
    from fill_thin_langs import READING_COL, coverage

    manifest = json.load(open(MANIFEST))
    assert hashlib.sha256(open(SHIPPED, "rb").read()).hexdigest() == manifest["shipped_sha256"]
    rows = load(SHIPPED)
    assert all(len(r) == READING_COL + 1 for r in json.loads(gzip.open(SHIPPED).read()))
    assert coverage(rows) == manifest["thin_langs"]["after"]
    for r in rows:
        assert (r[5] is None) == (r[9] is None)
    for lang, v in manifest["after"].items():
        if v["epitran"]:
            assert manifest["epitran_validation"][lang]["ship"]
        assert "llm" not in v
    assert not any(r[9] == "llm" for r in rows)
