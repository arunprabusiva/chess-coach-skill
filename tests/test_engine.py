"""End-to-end test with a real Stockfish: sample PGN in, coach.html out. No network.
Skipped when Stockfish isn't installed. It checks structure, not exact evaluations,
because those differ between Stockfish versions."""
import os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "plugins", "grandmind", "skills", "chess-coach", "scripts")
SAMPLE = os.path.join(ROOT, "example", "sample-games.pgn")
sys.path.insert(0, SCRIPTS)

import chess
import lib

try:
    ENGINE = lib.find_engine()
except SystemExit:
    ENGINE = None


@unittest.skipUnless(ENGINE, "Stockfish is not installed")
class FullRun(unittest.TestCase):
    def test_sample_to_coach_app(self):
        out = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, out)

        def run(name, *args):
            p = subprocess.run([sys.executable, os.path.join(SCRIPTS, name), "--out", out, *args],
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, f"{name}\n{p.stdout}\n{p.stderr}")
            return p.stdout

        games = ("--pgn", SAMPLE, "--user", "SamplePlayer")
        run("analyze.py", *games, "--max-games", "10")
        self.assertEqual(len(lib.load_evals(out)), 10)
        run("analyze.py", *games, "--max-games", "15")      # resumes: only 5 new games
        with open(os.path.join(out, "evals.jsonl")) as f:
            self.assertEqual(len(f.readlines()), 15)

        run("player_stats.py")
        run("puzzles.py", "--per-theme", "3")
        run("lessons.py")
        run("review.py")
        run("build_app.py", "--name", "Sample")

        puzzles = lib.load(os.path.join(out, "puzzles.json"))
        self.assertGreater(len(puzzles), 0)
        for z in puzzles:
            board = chess.Board(z["fen"])
            self.assertEqual({m.uci() for m in board.legal_moves}, set(z["legal"]), z["id"])

        with open(os.path.join(out, "coach.html"), encoding="utf-8") as f:
            html = f.read()
        self.assertNotIn("/*__COACH_DATA__*/null", html)
        self.assertIn("Sample", html)


if __name__ == "__main__":
    unittest.main()
