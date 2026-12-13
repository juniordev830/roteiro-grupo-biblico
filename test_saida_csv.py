import csv
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class ExportacaoCliTest(unittest.TestCase):
    def test_exemplo_completo(self):
        comando = [sys.executable, str(ROOT / "app.py"), str(ROOT / "exemplo.json")]
        dados = subprocess.check_output([*comando, '--csv']).decode("utf-8")
        linhas = list(csv.reader(io.StringIO(dados), delimiter=";"))
        self.assertEqual(linhas[0], ['fase', 'descricao', 'inicio', 'fim'])
        self.assertTrue(all(len(linha) == len(linhas[0]) for linha in linhas))
        self.assertIn('leitura', [celula for linha in linhas[1:] for celula in linha])

    def test_prefixos_de_planilha_preservam_o_texto_original(self):
        from relatorio_csv import celula

        for prefixo in ("＝", "＋", "－", "＠", "\t", "\r", "\n"):
            with self.subTest(prefixo=prefixo):
                texto = prefixo + "Referência"
                self.assertEqual(celula(texto), "'" + texto)
        self.assertEqual(celula("  ＝Referência"), "'  ＝Referência")
        self.assertEqual(celula("João － registro"), "João － registro")

    def test_celulas_com_formulas_e_numeros_negativos(self):
        from relatorio_csv import celula

        self.assertEqual(celula(" =A1"), "' =A1")
        self.assertEqual(celula(-2), -2)
        self.assertEqual(celula("João"), "João")

    def executar_csv_horarios(self, dados, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", "--csv-horarios", *args],
            input=json.dumps(dados), encoding="utf-8", capture_output=True,
        )

    def test_exporta_horarios_sem_perder_a_virada_de_dia(self):
        dados = {"referencia": "João 3", "minutos": 30, "hora_inicio": "23:55",
                 "atividades": [{"fase": "leitura", "descricao": "Leitura", "minutos": 10}]}
        resultado = self.executar_csv_horarios(dados)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        linhas = list(csv.reader(io.StringIO(resultado.stdout), delimiter=";"))
        self.assertEqual(linhas, [
            ["fase", "descricao", "inicio", "fim", "hora_inicio", "dia_inicio",
             "hora_fim", "dia_fim"],
            ["leitura", "Leitura", "0", "10", "23:55", "0", "00:05", "1"],
        ])
        relativo = subprocess.check_output(
            [sys.executable, str(ROOT / "app.py"), "-", "--csv"],
            input=json.dumps(dados), encoding="utf-8",
        )
        self.assertEqual(list(csv.reader(io.StringIO(relativo), delimiter=";")),
                         [linha[:4] for linha in linhas])

    def test_csv_horarios_vazio_retem_cabecalho_e_exige_hora_de_inicio(self):
        dados = {"referencia": "João 3", "minutos": 30, "atividades": []}
        faltante = self.executar_csv_horarios(dados)
        self.assertEqual(faltante.returncode, 2)
        self.assertIn("informe hora_inicio", faltante.stderr)
        self.assertEqual(faltante.stdout, "")
        vazio = self.executar_csv_horarios(dict(dados, hora_inicio="09:00"))
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        self.assertEqual(len(vazio.stdout.splitlines()), 1)
        self.assertIn('"hora_fim"', vazio.stdout)

    def test_csv_horarios_nao_se_combina_com_outro_formato(self):
        for formato in ("--csv", "--resumo"):
            with self.subTest(formato=formato):
                resultado = self.executar_csv_horarios({}, formato)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, "")

    def test_filtra_fase_normalizada_sem_recalcular_horarios(self):
        dados = {"referencia": "João 3", "minutos": 30, "hora_inicio": "23:55",
                 "atividades": [{"fase": "leitura", "descricao": "Leitura", "minutos": 10},
                                {"fase": "observação", "descricao": "Pergunta", "minutos": 5}]}
        resultado = self.executar_csv_horarios(dados, "--fase", " OBSERVACAO ")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        linhas = list(csv.reader(io.StringIO(resultado.stdout), delimiter=";"))
        self.assertEqual(linhas[1:], [["observação", "Pergunta", "10", "15",
                                       "00:05", "1", "00:10", "1"]])
        vazio = self.executar_csv_horarios(dados, "--fase", "aplicação")
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        self.assertEqual(vazio.stdout.splitlines(), resultado.stdout.splitlines()[:1])
        rejeitado = self.executar_csv_horarios(dados, "--fase", "outra")
        self.assertEqual(rejeitado.returncode, 2)
        self.assertEqual(rejeitado.stdout, "")

    def test_filtro_relativo_valida_atividades_ocultas_e_exige_formato_compativel(self):
        dados = {"referencia": "João 3", "minutos": 20, "atividades": [
            {"fase": "leitura", "descricao": "Leitura", "minutos": 10},
            {"fase": "aplicação", "descricao": "Aplicar", "minutos": 5},
        ]}
        comando = [sys.executable, str(ROOT / "app.py"), "-", "--fase", "APLICAÇÃO"]
        def executar(*args):
            return subprocess.run([*comando, *args], input=json.dumps(dados),
                                  encoding="utf-8", capture_output=True)
        resultado = executar("--csv")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        linhas = list(csv.reader(io.StringIO(resultado.stdout), delimiter=";"))
        self.assertEqual(linhas[1:], [["aplicação", "Aplicar", "10", "15"]])
        for formatos in ((), ("--resumo",)):
            with self.subTest(formatos=formatos):
                rejeitado = executar(*formatos)
                self.assertEqual(rejeitado.returncode, 2)
                self.assertEqual(rejeitado.stdout, "")
        dados["atividades"][0]["minutos"] = 0
        invalido = executar("--csv")
        self.assertEqual(invalido.returncode, 2)
        self.assertEqual(invalido.stdout, "")
        self.assertIn("inteiro", invalido.stderr)
