import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")
BASE = {
    "referencia": "João 15",
    "minutos": 20,
    "atividades": [
        {"fase": "leitura", "descricao": "Ler\no texto\u0007", "minutos": 10},
        {"fase": "aplicação", "descricao": "Conversar", "minutos": 5},
    ],
}


class SaidaTextoTest(unittest.TestCase):
    def executar(self, dados, *formatos):
        return subprocess.run(
            [sys.executable, str(APP), "-", "--texto", *formatos],
            input=json.dumps(dados), encoding="utf-8",
            capture_output=True, check=False, timeout=10,
        )

    def test_minutos_fases_e_referencia_em_texto_para_copiar(self):
        resultado = self.executar(BASE)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stderr, "")
        self.assertEqual(resultado.stdout.splitlines(), [
            "Roteiro: João 15",
            "0–10 min | leitura: Ler o texto\\x07",
            "10–15 min | aplicação: Conversar",
            "Fases pendentes: observação, interpretação",
            "Minutos livres: 5",
        ])

    def test_horarios_no_dia_seguinte_e_limite_da_reuniao(self):
        resultado = self.executar(dict(BASE, hora_inicio="23:55"))
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("0–10 min (23:55–00:05 [dia +1])", resultado.stdout)
        self.assertIn("10–15 min (00:05 [dia +1]–00:10 [dia +1])", resultado.stdout)
        self.assertIn("Horário limite: 00:15 [dia +1]", resultado.stdout)

    def test_arquivo_e_entrada_padrao_tem_mesma_saida(self):
        exemplo = APP.with_name("exemplo.json")
        resultado = subprocess.run(
            [sys.executable, str(APP), str(exemplo), "--texto"],
            encoding="utf-8", capture_output=True, check=True, timeout=10,
        )
        dados = json.loads(exemplo.read_text(encoding="utf-8"))
        self.assertEqual(resultado.stdout, self.executar(dados).stdout)

    def test_roteiro_vazio_explicito(self):
        resultado = self.executar(dict(BASE, atividades=[]))
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Nenhuma atividade planejada.", resultado.stdout)
        self.assertIn("Minutos livres: 20", resultado.stdout)

    def test_filtra_uma_fase_sem_recalcular_horarios_nem_mostrar_outras_atividades(self):
        resultado = self.executar(dict(BASE, hora_inicio="23:55"), "--fase", " APLICACAO ")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout.splitlines(), [
            "Roteiro: João 15",
            "Fase selecionada: aplicação",
            "10–15 min (00:05 [dia +1]–00:10 [dia +1]) | aplicação: Conversar",
        ])

    def test_fase_sem_atividade_tem_mensagem_especifica(self):
        resultado = self.executar(BASE, "--fase", "interpretação")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout.splitlines(), [
            "Roteiro: João 15",
            "Fase selecionada: interpretação",
            "Nenhuma atividade planejada nesta fase.",
        ])

    def test_fase_texto_valida_roteiro_inteiro_antes_de_imprimir(self):
        atividades = [dict(BASE["atividades"][0], minutos=0), BASE["atividades"][1]]
        for dados, fase, erro in (
            (dict(BASE, atividades=atividades), "aplicação", "inteiro"),
            (BASE, "outra", "Escolha"),
        ):
            with self.subTest(fase=fase):
                resultado = self.executar(dados, "--fase", fase)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, "")
                self.assertIn(erro, resultado.stderr)

    def test_invalido_ou_formato_concorrente_nao_gera_saida(self):
        for dados, formatos, erro in (
            (dict(BASE, minutos=1), (), "excede o tempo"),
            (BASE, ("--csv",), "--texto"),
        ):
            with self.subTest(formatos=formatos):
                resultado = self.executar(dados, *formatos)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, "")
                self.assertIn(erro, resultado.stderr)
                self.assertNotIn("Traceback", resultado.stderr)

    def test_texto_sem_descricoes_keeps_schedule_and_phase_filter(self):
        result = self.executar(dict(BASE, hora_inicio="23:55"), "--fase", "aplicação",
                               "--sem-descricoes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Roteiro: João 15", "Fase selecionada: aplicação",
            "10–15 min (00:05 [dia +1]–00:10 [dia +1]) | aplicação",
        ])
        for flags in (("--resumo", "--sem-descricoes"), ("--sem-descricoes",)):
            invalid = subprocess.run(
                [sys.executable, str(APP), "-", *flags], input=json.dumps(BASE),
                text=True, capture_output=True, timeout=10,
            )
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(invalid.stdout, "")
            self.assertIn("--sem-descricoes exige --texto", invalid.stderr)
