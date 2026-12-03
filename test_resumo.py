import json
import subprocess
import sys
import unittest
from pathlib import Path

APP = Path(__file__).with_name("app.py")


class ResumoTest(unittest.TestCase):
    def executar(self, atividades, total=40):
        dados = {"referencia": "João 15", "minutos": total, "atividades": atividades}
        return subprocess.run(
            [sys.executable, str(APP), "-", "--resumo"],
            input=json.dumps(dados).encode(), capture_output=True, check=False,
        )

    def test_soma_etapas_repetidas_e_distingue_tempo_livre(self):
        resultado = self.executar([
            {"fase": "leitura", "descricao": "Primeira leitura", "minutos": 5},
            {"fase": "APLICACAO", "descricao": "Aplicar ao tema", "minutos": 12},
            {"fase": "leitura", "descricao": "Releitura", "minutos": 3},
        ])
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout), {
            "referencia": "João 15",
            "minutos_por_fase": {"leitura": 8, "observação": 0,
                                 "interpretação": 0, "aplicação": 12},
            "minutos_planejados": 20, "minutos_livres": 20,
        })

    def test_agenda_vazia(self):
        resultado = self.executar([], total=10)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        dados = json.loads(resultado.stdout)
        self.assertEqual(dados["minutos_planejados"], 0)
        self.assertEqual(dados["minutos_livres"], 10)

    def test_nao_ignora_limite_da_reuniao(self):
        resultado = self.executar([
            {"fase": "leitura", "descricao": "Leitura", "minutos": 11},
        ], total=10)
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, b"")
        self.assertIn(b"excede", resultado.stderr)
