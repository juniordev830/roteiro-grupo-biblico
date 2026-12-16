import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest


class CsvSemDescricoesTest(unittest.TestCase):
    def exportar(self, *flags, duracao=20):
        dados = {"referencia": "João 1", "minutos": duracao, "atividades": [
            {"fase": "leitura", "descricao": "Detalhe reservado", "minutos": 7},
        ]}
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("app.py")), "-", *flags],
            input=json.dumps(dados), capture_output=True, encoding="utf-8",
        )

    def linhas(self, *flags):
        r = self.exportar(*flags)
        self.assertEqual(r.returncode, 0, r.stderr)
        return list(csv.reader(io.StringIO(r.stdout), delimiter=";"))

    def test_remove_coluna_e_preserva_intervalos(self):
        self.assertEqual(self.linhas("--csv", "--sem-descricoes"),
                         [["fase", "inicio", "fim"], ["leitura", "0", "7"]])
        self.assertEqual(self.linhas("--csv-horarios", "--inicio", "23:55", "--sem-descricoes"), [
            ["fase", "inicio", "fim", "hora_inicio", "dia_inicio", "hora_fim", "dia_fim"],
            ["leitura", "0", "7", "23:55", "0", "00:02", "1"],
        ])
        self.assertEqual(self.linhas("--csv", "--fase", "aplicação", "--sem-descricoes"),
                         [["fase", "inicio", "fim"]])
        self.assertEqual(self.linhas("--csv")[1][1], "Detalhe reservado")

    def test_exportacao_reduzida_nao_omite_validacao(self):
        r = self.exportar("--csv", "--sem-descricoes", duracao=3)
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, "")
