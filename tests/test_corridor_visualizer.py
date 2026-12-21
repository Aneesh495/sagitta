"""Exercise the public example renderer through its CLI."""
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "corridor_visualizer.py"


class CorridorVisualizerCLI(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], text=True,
                              capture_output=True, timeout=10)

    def test_rejects_invalid_counts_without_showing_a_different_corridor(self):
        for args in (("0",), ("-1",), ("75",), ("oops",), ("4", "5")):
            with self.subTest(args=args):
                result = self.run_cli(*args)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("Traceback", result.stderr)

    def test_explicit_count_and_default_count_are_used(self):
        for args, spans in (((), 4), (("3",), 3)):
            with self.subTest(args=args):
                result = self.run_cli(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"Spans: {spans} |", result.stdout)


if __name__ == "__main__":
    unittest.main()
