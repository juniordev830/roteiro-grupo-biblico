import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from app import run

ROOT = Path(__file__).resolve().parent

class InputValidationTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "exemplo.json").read_text(encoding="utf-8"))

    def test_root_must_be_object(self):
        for value in (None, [], "texto", 3, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                run(value)

    def test_valid_input_is_not_mutated(self):
        original = copy.deepcopy(self.data)
        run(self.data)
        self.assertEqual(self.data, original)

    def test_invalid_json_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.json"
            path.write_text('{"incompleto":', encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "app.py"), str(path)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)

    def test_missing_file_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(ROOT / "app.py"), str(Path(tmp) / "missing.json")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)

    def test_collection_requires_objects(self):
        for value in ({}, None, "", 42, [None], ["texto"], [[]], [True]):
            with self.subTest(value=value):
                data = copy.deepcopy(self.data)
                data['atividades'] = value
                with self.assertRaises(ValueError):
                    run(data)

    def test_invalid_collection_cli(self):
        self.data['atividades'] = {}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.json"
            path.write_text(json.dumps(self.data), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "app.py"), str(path)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)


    def test_cli_recusa_texto_incompleto_antes_de_exportar(self):
        self.data["hora_inicio"] = "19:00"
        self.data["atividades"][0]["descricao"] = "Leitura \ud83d"
        for args in ((), ("--csv",), ("--csv-horarios",)):
            with self.subTest(args=args):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "app.py"), "-", *args],
                    input=json.dumps(self.data),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("Unicode incompleto", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_cli_preserva_unicode_completo_no_json_e_no_csv(self):
        descricao = "Leitura 📖 em português"
        self.data["atividades"][0]["descricao"] = descricao
        for args in ((), ("--csv",)):
            with self.subTest(args=args):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "app.py"), "-", *args],
                    input=json.dumps(self.data),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(descricao, result.stdout)
