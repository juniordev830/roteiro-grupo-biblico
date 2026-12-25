import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

from tools.build_source_release import FILES, build


class PackageTests(unittest.TestCase):
    def test_reproducible_source_package_and_extracted_cli(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = root / "first.zip", root / "second.zip"
            build(first)
            build(second)
            original = first.read_bytes()
            self.assertEqual(original, second.read_bytes())
            with self.assertRaises(FileExistsError):
                build(first)
            self.assertEqual(original, first.read_bytes())
            source = root / "source"
            with zipfile.ZipFile(first) as archive:
                self.assertEqual(archive.namelist(), sorted(FILES))
                self.assertIsNone(archive.testzip())
                archive.extractall(source)
            example = source / "exemplo.json"
            digest = hashlib.sha256(example.read_bytes()).digest()

            def run(*args, payload=None):
                return subprocess.run([sys.executable, "app.py", *args], cwd=source,
                                      input=payload, capture_output=True, timeout=5,
                                      check=True).stdout.decode("utf-8")

            self.assertEqual(run("--version").strip(), "app.py 0.1.0")
            self.assertEqual(run("exemplo.json", "--validar"), "")
            normal = json.loads(run("exemplo.json"))
            self.assertEqual(normal["minutos_livres"], 5)
            self.assertEqual(normal, json.loads(run("-", payload=example.read_bytes())))
            self.assertEqual(json.loads(run("exemplo.json", "--resumo"))["minutos_planejados"], 40)
            rows = list(csv.DictReader(io.StringIO(run(
                "exemplo.json", "--inicio", "23:55", "--csv-horarios", "--sem-descricoes")), delimiter=";"))
            self.assertEqual(len(rows), 4)
            self.assertEqual(rows[0]["hora_fim"], "00:02")
            self.assertEqual(rows[0]["dia_fim"], "1")
            self.assertNotIn("descricao", rows[0])
            self.assertIn("Minutos livres: 10", run("exemplo.json", "--texto", "--simular-minutos", "50"))
            self.assertEqual(digest, hashlib.sha256(example.read_bytes()).digest())
