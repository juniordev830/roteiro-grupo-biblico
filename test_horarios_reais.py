import json
from pathlib import Path
import subprocess
import sys
import unittest

APP = Path(__file__).with_name("app.py")
BASE = {"referencia": "João 15", "minutos": 20, "atividades": [
    {"fase": "leitura", "descricao": "Leitura", "minutos": 10},
    {"fase": "aplicação", "descricao": "Aplicar", "minutos": 5},
]}


class HorariosReaisTest(unittest.TestCase):
    def executar(self, dados, *flags):
        return subprocess.run([sys.executable, str(APP), "-", *flags],
                              input=json.dumps(dados), text=True, capture_output=True,
                              check=False, timeout=10)

    def test_horarios_passam_da_meia_noite(self):
        processo = self.executar(dict(BASE, hora_inicio="23:55"))
        self.assertEqual(processo.returncode, 0, processo.stderr)
        saida = json.loads(processo.stdout)
        primeiro, segundo = saida["agenda"]
        self.assertEqual(primeiro["hora_inicio"], {"hora": "23:55", "dias_depois": 0})
        self.assertEqual(primeiro["hora_fim"], {"hora": "00:05", "dias_depois": 1})
        self.assertEqual(segundo["hora_inicio"], primeiro["hora_fim"])
        self.assertEqual(segundo["hora_fim"], {"hora": "00:10", "dias_depois": 1})
        self.assertEqual((primeiro["inicio"], primeiro["fim"]), (0, 10))
        self.assertEqual(saida["hora_limite"], {"hora": "00:15", "dias_depois": 1})
        self.assertEqual(saida["minutos_livres"], 5)

    def test_meia_noite_e_um_horario_inicial_valido(self):
        processo = self.executar(dict(BASE, hora_inicio="00:00"))
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(json.loads(processo.stdout)["hora_limite"],
                         {"hora": "00:20", "dias_depois": 0})

    def test_saida_anterior_e_csv_preservados(self):
        padrao = self.executar(BASE)
        self.assertEqual(padrao.returncode, 0, padrao.stderr)
        self.assertNotIn("hora_limite", json.loads(padrao.stdout))
        self.assertNotIn("hora_inicio", json.loads(padrao.stdout)["agenda"][0])
        csv = self.executar(BASE, "--csv")
        csv_com_hora = self.executar(dict(BASE, hora_inicio="23:55"), "--csv")
        self.assertEqual(csv.returncode, 0, csv.stderr)
        self.assertEqual(csv_com_hora.returncode, 0, csv_com_hora.stderr)
        self.assertEqual(csv_com_hora.stdout, csv.stdout)

    def test_rejeita_hora_fora_do_formato_e_do_intervalo(self):
        for hora in ("9:05", "24:00", "12:60", "08:00:00", "０２:００", None, 800):
            with self.subTest(hora=hora):
                processo = self.executar(dict(BASE, hora_inicio=hora))
                self.assertEqual(processo.returncode, 2, processo.stderr)
                self.assertEqual(processo.stdout, "")

    def test_inicio_na_cli_substitui_horario_e_mantem_duracoes(self):
        processo = self.executar(dict(BASE, hora_inicio="14:00"), "--inicio", "23:55")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(json.loads(processo.stdout),
                         json.loads(self.executar(dict(BASE, hora_inicio="23:55")).stdout))
        csv = self.executar(BASE, "--inicio", "23:55", "--csv-horarios")
        self.assertEqual(csv.returncode, 0, csv.stderr)
        self.assertEqual(csv.stdout,
                         self.executar(dict(BASE, hora_inicio="23:55"), "--csv-horarios").stdout)

    def test_inicio_invalido_ou_sem_horario_no_formato_falha_sem_saida(self):
        for flags in (("--inicio", "24:00"), ("--inicio", "23:55", "--resumo"),
                      ("--inicio", "23:55", "--csv")):
            with self.subTest(flags=flags):
                erro = self.executar(BASE, *flags)
                self.assertEqual(erro.returncode, 2)
                self.assertEqual(erro.stdout, "")
