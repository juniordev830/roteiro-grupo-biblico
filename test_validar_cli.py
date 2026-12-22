import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parent
EXEMPLO = ROOT / "exemplo.json"


class ValidarCliTest(unittest.TestCase):
    def executar(self, *args, entrada=None):
        return subprocess.run([sys.executable, str(ROOT / "app.py"), *args],
                              input=entrada, capture_output=True, timeout=5)

    def test_valida_arquivo_e_stdin_sem_imprimir_nem_alterar_entrada(self):
        original = EXEMPLO.read_bytes()
        for arquivo, entrada in ((str(EXEMPLO), None), ("-", original)):
            with self.subTest(arquivo=arquivo):
                r = self.executar(arquivo, "--validar", "--inicio", "23:55",
                                  "--reservar-minutos", "5", "--exigir-fases-completas",
                                  entrada=entrada)
                self.assertEqual((r.returncode, r.stdout, r.stderr), (0, b"", b""))
        self.assertEqual(EXEMPLO.read_bytes(), original)

    def test_valida_folga_e_fases_obrigatorias(self):
        original = EXEMPLO.read_bytes()
        r = self.executar("-", "--validar", "--simular-minutos", "42",
                          "--reservar-minutos", "3", entrada=original)
        self.assertEqual((r.returncode, r.stdout), (2, b""))
        self.assertIn(b"deixa 2 min livres", r.stderr)
        dados = json.loads(original)
        dados["atividades"].pop()
        r = self.executar("-", "--validar", "--exigir-fases-completas",
                          entrada=json.dumps(dados).encode())
        self.assertEqual((r.returncode, r.stdout), (2, b""))
        self.assertIn(b"Fases pendentes", r.stderr)

    def test_nao_combina_com_formatos_ou_recortes_visuais(self):
        for outras in (("--resumo",), ("--csv",), ("--csv-horarios",), ("--texto",),
                       ("--fase", "leitura"), ("--sem-descricoes",)):
            with self.subTest(outras=outras):
                r = self.executar(str(EXEMPLO), "--validar", *outras)
                self.assertEqual((r.returncode, r.stdout), (2, b""))
                self.assertIn(outras[0].encode(), r.stderr)
