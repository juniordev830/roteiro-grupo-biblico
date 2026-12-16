import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parent


class SimularMinutosTest(unittest.TestCase):
    def test_muda_apenas_o_limite_da_execucao_e_preserva_o_arquivo(self):
        arquivo = ROOT / "exemplo.json"
        antes = arquivo.read_bytes()

        def executar(*args):
            return subprocess.run(
                [sys.executable, str(ROOT / "app.py"), str(arquivo), *args],
                capture_output=True, text=True, encoding="utf-8", check=False,
            )

        normal = executar("--inicio", "23:55")
        alterado = executar("--inicio", "23:55", "--simular-minutos", "50")
        self.assertEqual(normal.returncode, 0, normal.stderr)
        self.assertEqual(alterado.returncode, 0, alterado.stderr)
        dados = json.loads(alterado.stdout)
        self.assertEqual(dados["agenda"], json.loads(normal.stdout)["agenda"])
        self.assertEqual(dados["hora_limite"], {"hora": "00:45", "dias_depois": 1})
        self.assertEqual(dados["minutos_livres"], 10)
        for minutos in ("39", "0"):
            rejeitado = executar("--resumo", "--simular-minutos", minutos)
            self.assertEqual((rejeitado.returncode, rejeitado.stdout), (2, ""))
        self.assertEqual(arquivo.read_bytes(), antes)
