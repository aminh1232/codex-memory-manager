import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Commands(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def cli(self, *args, stdin="", code=0):
        result = subprocess.run(
            [sys.executable, "-S", "-X", "utf8", "-m", "codex_memory",
             "--root", str(self.root), *args],
            input=stdin, capture_output=True, encoding="utf-8",
            cwd=Path(__file__).resolve().parents[1],
        )
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout.rstrip()

    def test_instructions_preserve_existing_text(self):
        file = self.root / "AGENTS.md"
        file.write_bytes(b"Keep this\r\n")
        self.cli("agents", "set", "First")
        with file.open("ab") as stream:
            stream.write(b"Keep this too\r\n")
        self.cli("agents", "set", "Second")
        data = file.read_bytes()
        self.assertTrue(data.startswith(b"Keep this\r\n"))
        self.assertTrue(data.endswith(b"Keep this too\r\n"))
        self.assertNotIn(b"First", data)
        self.assertIn("Second", self.cli("agents", "show"))

    def test_broken_marker_is_safe(self):
        file = self.root / "AGENTS.md"
        file.write_bytes(b"<!-- cmm:begin -->")
        self.cli("agents", "set", "new", code=1)
        self.assertEqual(file.read_bytes(), b"<!-- cmm:begin -->")

    def test_journals_are_independent(self):
        for topic in ("memory", "log"):
            self.cli(topic, "add", topic + " one")
            self.cli(topic, "add", topic + " two")
            lines = self.cli(topic, "show").splitlines()
            self.assertEqual(len(lines), 2)
            self.assertTrue(lines[0].endswith(topic + " one"))
            self.assertTrue(lines[1].endswith(topic + " two"))

    def test_state_survives_restart(self):
        self.cli("state", "save", "old")
        self.cli("state", "save", "-", stdin="Đã xong\nNext step")
        self.cli("state", "save", " ", code=1)
        self.assertEqual(self.cli("state", "show"), "Đã xong\nNext step")

    def test_missing_file_is_read_only(self):
        self.assertEqual(self.cli("memory", "show"), "")
        self.assertEqual(list(self.root.iterdir()), [])
