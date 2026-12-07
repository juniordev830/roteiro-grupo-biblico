# Roteiro legível no terminal

A pessoa que conduz a reunião pode copiar ou imprimir a agenda sem converter
JSON ou abrir uma planilha. O cálculo da agenda é o mesmo dos outros formatos.

## Aceitação

- `--texto` lê arquivo ou stdin e imprime a referência, as atividades na ordem,
  as fases pendentes e os minutos livres.
- Sem hora inicial, cada atividade mostra seu intervalo em minutos. Com hora
  inicial, mostra também as horas de relógio e a indicação de dia após a
  meia-noite, assim como o horário de encerramento previsto.
- Sem atividades, informa que não há atividades planejadas. Textos dos registros
  cabem em uma linha e caracteres de controle não são enviados brutos ao terminal.
- `--texto` é exclusivo dos demais formatos. Em entrada inválida, retorna código 2
  e não produz uma saída parcial. JSON, CSV e resumo mantêm o comportamento atual.

Verificação: `python -m unittest -v test_saida_texto`.
