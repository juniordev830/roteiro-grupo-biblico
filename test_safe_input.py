from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parent


class SafeInputTests(unittest.TestCase):
    def execute(self, path, *args, raw=None):
        return subprocess.run([sys.executable, str(ROOT / "app.py"), str(path), *args],
                              input=raw, capture_output=True, timeout=2)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO")
    def test_named_pipe_fails_without_waiting_for_writer(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "pipe"
            os.mkfifo(path)
            result = self.execute(path)
            self.assertEqual((result.returncode, result.stdout), (2, b""))

    def test_file_errors_do_not_echo_private_paths(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "PRIVATE_NAME"
            result = self.execute(path)
            self.assertEqual((result.returncode, result.stdout), (2, b""))
            self.assertNotIn(b"PRIVATE_NAME", result.stderr)

    def test_duplicate_field_diagnostic_omits_private_key(self):
        result = self.execute("-", raw=b'{"PRIVATE_KEY":1,"PRIVATE_KEY":2}')
        self.assertEqual((result.returncode, result.stdout), (2, b""))
        self.assertIn(b"Campo JSON repetido", result.stderr)
        self.assertNotIn(b"PRIVATE_KEY", result.stderr)

    def test_regular_symlink_and_source_preserved(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "link.json"
            source = ROOT / "exemplo.json"
            before = source.read_bytes()
            try:
                path.symlink_to(source)
            except OSError:
                self.skipTest("symbolic links unavailable")
            result = self.execute(path, "--validar")
            self.assertEqual((result.returncode, result.stdout, result.stderr), (0,b"",b""))
            self.assertEqual(before, source.read_bytes())
