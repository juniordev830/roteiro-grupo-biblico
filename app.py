'Distribua o tempo da reunião entre leitura, observação, interpretação e aplicação.'


import re
from unicodedata import combining, normalize


def texto(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Use texto não vazio.")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("O texto contém um caractere Unicode incompleto.") from None
    return value.strip()


def inteiro(value, minimo=0):
    if type(value) is not int or value < minimo:
        raise ValueError(f"Use um número inteiro a partir de {minimo}.")
    return value


def chave(value):
    return "".join(c for c in normalize("NFKD", texto(value).casefold()) if not combining(c))


ETAPAS = ("leitura", "observação", "interpretação", "aplicação")
FASES = {chave(fase): fase for fase in ETAPAS}


def validar_fase(value):
    fase = FASES.get(chave(value))
    if fase is None:
        raise ValueError("Escolha leitura, observação, interpretação ou aplicação.")
    return fase


def minutos_do_horario(value):
    horario = texto(value)
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", horario):
        raise ValueError("Informe hora_inicio no formato HH:MM (00:00 a 23:59).")
    hora, minuto = map(int, horario.split(":"))
    return hora * 60 + minuto


def horario_com_deslocamento(inicio, deslocamento):
    dias, minuto_do_dia = divmod(inicio + deslocamento, 24 * 60)
    hora, minuto = divmod(minuto_do_dia, 60)
    return {"hora": f"{hora:02d}:{minuto:02d}", "dias_depois": dias}


def run(data):
    if not isinstance(data, dict):
        raise ValueError("A entrada deve ser um objeto JSON.")
    if not isinstance(data["atividades"], list) or any(not isinstance(item, dict) for item in data["atividades"]):
        raise ValueError("O campo atividades deve ser uma lista de objetos.")
    limite = inteiro(data["minutos"], 1)
    inicio_real = minutos_do_horario(data["hora_inicio"]) if "hora_inicio" in data else None
    atual, agenda = 0, []
    for item in data["atividades"]:
        fase = validar_fase(item["fase"])
        fim = atual + inteiro(item["minutos"], 1)
        if fim > limite:
            raise ValueError("O roteiro excede o tempo disponível.")
        agenda.append({"fase": fase, "descricao": texto(item["descricao"]),
                       "inicio": atual, "fim": fim})
        if inicio_real is not None:
            agenda[-1]["hora_inicio"] = horario_com_deslocamento(inicio_real, atual)
            agenda[-1]["hora_fim"] = horario_com_deslocamento(inicio_real, fim)
        atual = fim
    realizadas = {item["fase"] for item in agenda}
    resultado = {"referencia": texto(data["referencia"]), "agenda": agenda,
                 "fases_pendentes": [fase for fase in ETAPAS if fase not in realizadas],
                 "minutos_livres": limite - atual}
    if inicio_real is not None:
        resultado["hora_limite"] = horario_com_deslocamento(inicio_real, limite)
    return resultado


def resumir(roteiro):
    minutos = dict.fromkeys(ETAPAS, 0)
    for etapa in roteiro["agenda"]:
        minutos[etapa["fase"]] += etapa["fim"] - etapa["inicio"]
    return {
        "referencia": roteiro["referencia"],
        "minutos_por_fase": minutos,
        "minutos_planejados": sum(minutos.values()),
        "minutos_livres": roteiro["minutos_livres"],
    }


def texto_de_uma_linha(valor):
    linha = " ".join(valor.split())
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in linha)


def formatar_horario(horario):
    dias = horario["dias_depois"]
    return horario["hora"] + (f" [dia +{dias}]" if dias else "")


def escrever_texto(roteiro, destino, *, fase=None, incluir_descricoes=True):
    print(f"Roteiro: {texto_de_uma_linha(roteiro['referencia'])}", file=destino)
    if fase is not None:
        print(f"Fase selecionada: {fase}", file=destino)
    if not roteiro["agenda"]:
        mensagem = "Nenhuma atividade planejada." if fase is None else "Nenhuma atividade planejada nesta fase."
        print(mensagem, file=destino)
    for item in roteiro["agenda"]:
        faixa = f"{item['inicio']}–{item['fim']} min"
        if "hora_inicio" in item:
            inicio = formatar_horario(item["hora_inicio"])
            fim = formatar_horario(item["hora_fim"])
            faixa += f" ({inicio}–{fim})"
        linha = f"{faixa} | {item['fase']}"
        if incluir_descricoes:
            linha += ": " + texto_de_uma_linha(item["descricao"])
        print(linha, file=destino)
    if fase is not None:
        return
    if "hora_limite" in roteiro:
        print(f"Horário limite: {formatar_horario(roteiro['hora_limite'])}", file=destino)
    pendentes = ", ".join(roteiro["fases_pendentes"]) or "nenhuma"
    print(f"Fases pendentes: {pendentes}", file=destino)
    print(f"Minutos livres: {roteiro['minutos_livres']}", file=destino)


import argparse
from contextlib import nullcontext
import sys
from relatorio_csv import escrever_csv
import json
import os
import stat


def objeto_sem_campos_repetidos(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("Campo JSON repetido.")
        objeto[chave] = valor
    return objeto


def rejeitar_constante_json(constante):
    raise ValueError(f"Constante numérica inválida em JSON: {constante}.")


VERSION = "0.1.0"
MAX_JSON_BYTES = 1_000_000


def abrir_arquivo_regular(caminho):
    """Read the actual opened descriptor; never wait for a FIFO writer on POSIX."""
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(caminho, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("A entrada deve ser um arquivo regular.")
        return os.fdopen(fd, "rb")
    except BaseException:
        os.close(fd)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument("entrada", help="Arquivo JSON com os dados ou - para a entrada padrão")
    formatos = parser.add_mutually_exclusive_group()
    formatos.add_argument("--validar", action="store_true", help="Validar o roteiro completo sem imprimir a agenda")
    formatos.add_argument("--resumo", action="store_true", help="Somar minutos por fase do roteiro")
    formatos.add_argument("--csv", action="store_true", help="Exportar as etapas e os minutos da reunião em CSV")
    formatos.add_argument("--texto", action="store_true", help="Imprimir um roteiro legível para copiar")
    formatos.add_argument(
        "--csv-horarios", action="store_true",
        help="Exportar em CSV com os horários de relógio e os dias decorridos",
    )
    parser.add_argument("--inicio", metavar="HH:MM",
                        help="Simular outro horário inicial sem editar o cenário")
    parser.add_argument("--simular-minutos", type=int, metavar="MINUTOS",
                        help="Simular outra duração total sem editar o cenário")
    parser.add_argument("--reservar-minutos", type=int, metavar="MINUTOS",
                        help="Exigir esta folga no roteiro completo, sem alterar a duração")
    parser.add_argument("--fase", metavar="ETAPA", help="Mostrar somente uma fase em texto ou CSV")
    parser.add_argument("--sem-descricoes", action="store_true",
                        help="Mostrar horários e fases sem as descrições das atividades")
    parser.add_argument("--exigir-fases-completas", action="store_true",
                        help="Recusar a saída se faltar alguma das quatro fases no roteiro")
    args = parser.parse_args()
    if args.inicio is not None and (args.csv or args.resumo):
        parser.error("--inicio exige um formato com horários de relógio: JSON, --texto ou --csv-horarios.")
    if args.sem_descricoes and not (args.texto or args.csv or args.csv_horarios):
        parser.error("--sem-descricoes exige --texto, --csv ou --csv-horarios.")
    if args.fase is not None and not (args.texto or args.csv or args.csv_horarios):
        parser.error("--fase exige --texto, --csv ou --csv-horarios.")

    try:
        entrada = nullcontext(sys.stdin.buffer) if args.entrada == "-" else abrir_arquivo_regular(args.entrada)
        with entrada as source:
            raw = source.read(MAX_JSON_BYTES + 1)
        if len(raw) > MAX_JSON_BYTES:
            raise ValueError("JSON excede o limite de 1 MB.")
        data = json.loads(
            raw.decode("utf-8-sig"),
            object_pairs_hook=objeto_sem_campos_repetidos,
            parse_constant=rejeitar_constante_json,
        )
        if not isinstance(data, dict):
            raise ValueError("A entrada deve ser um objeto JSON.")
        if args.inicio is not None:
            data = {**data, "hora_inicio": args.inicio}
        if args.simular_minutos is not None:
            inteiro(data["minutos"], 1)
            data = {**data, "minutos": args.simular_minutos}
        result = run(data)
        if args.reservar_minutos is not None:
            reserva = inteiro(args.reservar_minutos)
            livres = result["minutos_livres"]
            if livres < reserva:
                raise ValueError(f"O roteiro deixa {livres} min livres; a reserva exige {reserva} min.")
        if args.exigir_fases_completas and result["fases_pendentes"]:
            pendentes = ", ".join(result["fases_pendentes"])
            raise ValueError(f"Fases pendentes no roteiro: {pendentes}.")
        if args.csv_horarios and "hora_limite" not in result:
            raise ValueError("Para usar --csv-horarios, informe hora_inicio no JSON.")
        fase = validar_fase(args.fase) if args.fase is not None else None
        if fase is not None:
            result["agenda"] = [item for item in result["agenda"] if item["fase"] == fase]
        if args.resumo:
            result = resumir(result)
    except RecursionError:
        parser.exit(2, "O JSON tem níveis de aninhamento demais.\n")
    except OSError:
        parser.exit(2, "Não foi possível ler a entrada.\n")
    except (KeyError, TypeError, ValueError, UnicodeError) as exc:
        parser.exit(2, f"Erro nos dados ou na execução: {exc}\n")

    if args.validar:
        return

    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if args.csv or args.csv_horarios:
        escrever_csv(result, sys.stdout, com_horarios=args.csv_horarios,
                     incluir_descricoes=not args.sem_descricoes)
    elif args.texto:
        escrever_texto(result, sys.stdout, fase=fase, incluir_descricoes=not args.sem_descricoes)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

