"""Offline tests: no network and no Stockfish. Engine results come from a recorded fixture,
so the same input always gives the same numbers.

    pip install chess
    python -m unittest discover -s tests -v
"""
import json, os, shutil, subprocess, sys, tempfile, unittest, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "plugins", "grandmind", "skills", "chess-coach")
SCRIPTS = os.path.join(SKILL, "scripts")
SAMPLE = os.path.join(ROOT, "example", "sample-games.pgn")
EVALS = os.path.join(ROOT, "tests", "fixtures", "sample-evals.jsonl")
sys.path.insert(0, SCRIPTS)

import chess
import lib, motifs


class Scoring(unittest.TestCase):
    def test_winning_chances(self):
        self.assertAlmostEqual(lib.wp(0), 50)
        self.assertAlmostEqual(lib.wp(150) + lib.wp(-150), 100)
        self.assertGreater(lib.wp(300), lib.wp(100))
        self.assertEqual(lib.wp(9999), lib.wp(1500))      # mates are capped

    def test_accuracy_range(self):
        self.assertAlmostEqual(lib.acc(0), 100, places=1)
        self.assertEqual(lib.acc(100), 0)

    def test_mate_wording(self):
        self.assertEqual(lib.fmt_cp(9999), "mate in 1")
        self.assertEqual(lib.fmt_cp(9997), "mate in 2")
        self.assertEqual(lib.fmt_cp(150), "+1.5")

    def test_time_controls(self):
        self.assertEqual(lib.parse_tc("600"), (600, 0, "rapid"))
        self.assertEqual(lib.parse_tc("180+2"), (180, 2, "blitz"))
        self.assertEqual(lib.parse_tc("60"), (60, 0, "bullet"))
        self.assertEqual(lib.parse_tc("1/86400")[2], "daily")

    def test_opening_families(self):
        self.assertEqual(lib.opening_family("Sicilian Defense: Najdorf Variation"), "Sicilian Defense")
        self.assertEqual(lib.opening_family("Caro Kann Defense Advance Variation"), "Caro-Kann Defense")


class Tactics(unittest.TestCase):
    def tags(self, fen, move):
        b = chess.Board(fen)
        self.assertTrue(b.is_valid(), fen)
        return motifs.motifs_of_move(b, chess.Move.from_uci(move))

    def test_knight_fork(self):
        self.assertIn("fork", self.tags("r3k3/8/8/3N4/8/8/8/4K3 w - - 0 1", "d5c7"))

    def test_pin(self):
        self.assertIn("pin", self.tags("4k3/8/2n5/8/8/8/8/4KB2 w - - 0 1", "f1b5"))

    def test_skewer(self):
        self.assertIn("skewer", self.tags("q7/8/8/k7/8/8/8/1R4K1 w - - 0 1", "b1a1"))

    def test_loose_piece(self):
        self.assertIn("free", self.tags("4k3/8/8/3n4/8/8/8/3RK3 w - - 0 1", "d1d5"))

    def test_back_rank_mate(self):
        self.assertEqual(self.tags("6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1", "a1a8"), {"backrank"})

    def test_smothered_mate(self):
        self.assertEqual(self.tags("6rk/6pp/8/6N1/8/8/8/6K1 w - - 0 1", "g5f7"), {"smothered"})

    def test_quiet_move_has_no_tactic(self):
        self.assertEqual(motifs.motifs_of_move(chess.Board(), chess.Move.from_uci("e2e4")), set())


class SampleGames(unittest.TestCase):
    """Parse the sample PGN and build the profile from recorded engine results."""

    @classmethod
    def setUpClass(cls):
        cls.out = tempfile.mkdtemp()
        cls.games = lib.read_games(SAMPLE, "sampleplayer")       # username case must not matter
        # --estimate prepares the games without starting the engine
        cls.run_script("analyze.py", "--pgn", SAMPLE, "--user", "SamplePlayer", "--estimate")
        shutil.copy(EVALS, os.path.join(cls.out, "evals.jsonl"))
        cls.run_script("player_stats.py")
        cls.stats = lib.load(os.path.join(cls.out, "stats.json"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.out)

    @classmethod
    def run_script(cls, name, *args):
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, name), "--out", cls.out, *args],
                           capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if p.returncode:
            raise AssertionError(f"{name} failed:\n{p.stdout}\n{p.stderr}")
        return p.stdout

    def test_every_game_is_read(self):
        self.assertEqual(len(self.games), 40)
        self.assertEqual({g["cat"] for g in self.games}, {"rapid"})
        self.assertTrue(all(len(g["moves"]) == len(g["clk"]) for g in self.games))

    def test_unknown_player_has_no_games(self):
        self.assertEqual(lib.read_games(SAMPLE, "nobody"), [])

    def test_recorded_results_match_the_games(self):
        self.assertEqual(len(lib.load_evals(self.out)), 40)

    def test_profile_numbers(self):
        S = self.stats
        self.assertEqual((S["n_all"], S["n_an"], S["n_moves"]), (40, 40, 1460))
        self.assertAlmostEqual(S["bl_per_game"], 2.1, places=2)
        self.assertEqual(S["blindspots"]["allowed"]["free"], 20)
        self.assertEqual(S["blindspots"]["missed"]["fork"], 6)

    def test_same_input_same_output(self):
        self.run_script("player_stats.py")
        self.assertEqual(lib.load(os.path.join(self.out, "stats.json")), self.stats)

    def test_checkin_runs(self):
        self.assertTrue(self.run_script("checkin.py").strip())


class Package(unittest.TestCase):
    def test_uploads_match_the_skill_folder(self):
        """chess-coach.zip and chess-coach.skill must be rebuilt whenever the skill changes."""
        norm = lambda b: b.replace(b"\r\n", b"\n")
        want = {}
        for d, dirs, files in os.walk(SKILL):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for f in files:
                p = os.path.join(d, f)
                with open(p, "rb") as h:
                    want["chess-coach/" + os.path.relpath(p, SKILL).replace(os.sep, "/")] = norm(h.read())
        for name in ("chess-coach.zip", "chess-coach.skill"):
            with zipfile.ZipFile(os.path.join(ROOT, name)) as z:
                got = {n: norm(z.read(n)) for n in z.namelist() if not n.endswith("/")}
            self.assertEqual(sorted(got), sorted(want), name)
            self.assertEqual([n for n in want if got[n] != want[n]], [], name)

    def test_manifests_agree(self):
        with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as f:
            entry = json.load(f)["plugins"][0]
        with open(os.path.join(ROOT, "plugins", "grandmind", ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            plugin = json.load(f)
        self.assertEqual((entry["name"], entry["version"]), (plugin["name"], plugin["version"]))


if __name__ == "__main__":
    unittest.main()
