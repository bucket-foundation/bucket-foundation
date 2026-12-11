import os, pathlib, subprocess, sys, tempfile, types, unittest
import numpy as np

ENGINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ENGINE))
sys.modules.setdefault("sentence_transformers", types.SimpleNamespace(SentenceTransformer=None))
import labels_v2 as lv
from forward_v2 import file_interval, nexus_usable, same_file_reach

OPEN = '@[category research open, AMS 11]\ntheorem erdos_7 : ∀ n : ℕ, n < n + 1 := by\n  sorry\n'
SOLVED = OPEN.replace("research open", "research solved")


def git_commit(repo, day):
    env = {**os.environ, "GIT_AUTHOR_DATE": f"{day}T12:00:00+00:00", "GIT_COMMITTER_DATE": f"{day}T12:00:00+00:00", "GIT_AUTHOR_NAME": "f", "GIT_AUTHOR_EMAIL": "f@example.org",
           "GIT_COMMITTER_NAME": "f", "GIT_COMMITTER_EMAIL": "f@example.org"}
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "--no-verify", "--no-gpg-sign", "-m", day], check=True, env=env)


def commit(repo, day, files):
    for name, text in files.items():
        path = repo / "FormalConjectures" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if text is None:
            path.unlink()
        else:
            path.write_text(text)
    env = {**os.environ, "GIT_AUTHOR_DATE": f"{day}T12:00:00+00:00", "GIT_COMMITTER_DATE": f"{day}T12:00:00+00:00", "GIT_AUTHOR_NAME": "f", "GIT_AUTHOR_EMAIL": "f@example.org",
           "GIT_COMMITTER_NAME": "f", "GIT_COMMITTER_EMAIL": "f@example.org"}
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "--no-verify", "--no-gpg-sign", "-m", day], check=True, env=env)


class HistoryTest(unittest.TestCase):
    def test_added_solved_removed(self):
        with tempfile.TemporaryDirectory() as d:
            repo = pathlib.Path(d)
            subprocess.run(["git", "-C", d, "init", "-q"], check=True)
            commit(repo, "2026-01-01", {"E/7.lean": OPEN, "E/8.lean": OPEN.replace("erdos_7", "erdos_8")})
            commit(repo, "2026-02-01", {"E/7.lean": SOLVED})
            commit(repo, "2026-03-01", {"E/8.lean": None})
            s = lv.history(d)
            self.assertEqual(s["E/7.lean::erdos_7"]["added"], "2026-01-01")
            self.assertEqual(s["E/7.lean::erdos_7"]["solved"], "2026-02-01")
            self.assertEqual(s["E/8.lean::erdos_8"]["removed"], "2026-03-01")
            self.assertEqual(s["E/8.lean::erdos_8"]["solved"], "")

    def test_reopened(self):
        s = lv.advance({}, "2026-01-01", "a.lean", {"t": "open"})
        lv.advance(s, "2026-02-01", "a.lean", {"t": "solved"})
        lv.advance(s, "2026-03-01", "a.lean", {"t": "open"})
        self.assertEqual((s["a.lean::t"]["solved"], s["a.lean::t"]["reopened"]), ("2026-02-01", "2026-03-01"))

    def test_file_bootstrap_interval(self):
        y = np.array([0, 1, 0, 1, 0, 1, 0, 1], bool)
        lo, hi = file_interval(y.astype(float), y, list("aabbccdd"), np.random.default_rng(0), 50)
        self.assertEqual((lo, hi), (1.0, 1.0))

    def test_born_solved_has_no_flip(self):
        s = lv.advance({}, "2026-01-01", "a.lean", {"t": "solved"})
        self.assertEqual(s["a.lean::t"]["solved"], "")


class FlagTest(unittest.TestCase):
    def test_finite(self):
        self.assertTrue(lv.finite_checkable(": ∀ n ∈ Finset.range 100, n ^ 2 ≠ 2"))
        self.assertFalse(lv.finite_checkable("(n : ℕ) : n < n + 1"))
        self.assertFalse(lv.finite_checkable(": ∀ x : ℝ, x ^ 2 ≥ 0"))

    def test_counterexample(self):
        self.assertTrue(lv.counterexample_shaped(": ∀ n : ℕ, n ^ 2 ≠ 2"))
        self.assertTrue(lv.counterexample_shaped(": ¬ ∃ n : ℕ, n ^ 2 = 2"))
        self.assertFalse(lv.counterexample_shaped(": ∀ n : ℕ, ∃ p, n < p"))
        self.assertFalse(lv.counterexample_shaped(": ∀ x : ℝ, x ^ 2 ≥ 0"))


class NexusTest(unittest.TestCase):
    def test_rows_and_join(self):
        paths = ["APNOutputs/ErdosProblems/erdos_7.lean", "APNOutputs/OEIS/a000045_c.lean", "README.md"]
        table = lv.nexus_rows("erdos_7\nerdos_7.variants.x\nerdos_9\n", paths, "a000045_c 45_ab.lean\noeis_99_c 99_cd.lean\n")
        keyed = {(r["source"], r["key"]): r for r in table}
        self.assertEqual(keyed[("erdos", "erdos_9")]["failed"], 1)
        self.assertEqual(keyed[("oeis", "45")]["solved"], 1)
        self.assertEqual(keyed[("oeis", "99")]["failed"], 1)
        j = lv.nexus_join("ErdosProblems/7.lean", "Erdos7.erdos_7.variants.x", table)
        self.assertEqual((j["nexus_attempted"], j["nexus_failed"], j["nexus_problem_solved"]), (1, 1, 1))
        self.assertEqual(lv.nexus_join("OEIS/45.lean", "a", table)["nexus_problem_solved"], 1)

    def test_asof_uses_history_before_cutoff(self):
        with tempfile.TemporaryDirectory() as d:
            nx, fc = pathlib.Path(d) / "nx", pathlib.Path(d) / "fc"
            for r in (nx, fc):
                r.mkdir()
                subprocess.run(["git", "-C", str(r), "init", "-q", "-b", "main"], check=True)
            (nx / "erdos_problems_attempted.txt").write_text("erdos_7\n")
            git_commit(nx, "2026-06-01")
            (nx / "APNOutputs" / "ErdosProblems").mkdir(parents=True)
            (nx / "APNOutputs" / "ErdosProblems" / "erdos_7.lean").write_text("")
            git_commit(nx, "2026-11-01")
            (fc / "FormalConjectures" / "OEIS" / "Auto").mkdir(parents=True)
            (fc / "FormalConjectures" / "OEIS" / "Auto" / "THEOREM_MAPPING.txt").write_text("")
            git_commit(fc, "2026-05-01")
            subprocess.run(["git", "-C", str(fc), "branch", "auto_oeis"], check=True)
            table, meta = lv.nexus_asof(str(nx), str(fc), "2026-09-30")
            self.assertEqual(meta["nexus_date"], "2026-06-01")
            self.assertEqual({r["key"]: r["solved"] for r in table}, {"erdos_7": 0})
            self.assertTrue(nexus_usable(meta, "2026-09-30"))
            self.assertFalse(nexus_usable(meta, "2026-05-15"))
            self.assertIsNone(lv.nexus_asof(str(nx), str(fc), "2026-01-01")[0])


class ReachTest(unittest.TestCase):
    def test_same_file_only(self):
        emb = np.eye(3)
        emb[1] = emb[0]
        r = same_file_reach(emb, ["a", "a", "b"], np.array([False, True, True]))
        self.assertEqual(list(r), [1.0, 0.0, 0.0])


if __name__ == "__main__":
    unittest.main()
