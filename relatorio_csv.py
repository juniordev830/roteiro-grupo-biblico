import csv


def celula(valor):
    """Mantém texto com aparência de fórmula como texto em planilhas."""
    if not isinstance(valor, str):
        return valor
    prefixos = ("=", "+", "-", "@", "＝", "＋", "－", "＠")
    if valor.lstrip().startswith(prefixos) or valor.startswith(("\t", "\r", "\n")):
        return "'" + valor
    return valor


def linhas(relatorio, *, com_horarios=False, incluir_descricoes=True):
    for item in relatorio["agenda"]:
        linha = (item["fase"],)
        if incluir_descricoes:
            linha += (item["descricao"],)
        linha += (item["inicio"], item["fim"])
        if com_horarios:
            inicio, fim = item["hora_inicio"], item["hora_fim"]
            linha += (inicio["hora"], inicio["dias_depois"],
                      fim["hora"], fim["dias_depois"])
        yield linha


def escrever_csv(relatorio, destino, *, com_horarios=False, incluir_descricoes=True):
    escritor = csv.writer(destino, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\n")
    cabecalho = ("fase", "descricao", "inicio", "fim") if incluir_descricoes else ("fase", "inicio", "fim")
    if com_horarios:
        cabecalho += ("hora_inicio", "dia_inicio", "hora_fim", "dia_fim")
    escritor.writerow(cabecalho)
    for linha in linhas(relatorio, com_horarios=com_horarios, incluir_descricoes=incluir_descricoes):
        escritor.writerow([celula(valor) for valor in linha])
