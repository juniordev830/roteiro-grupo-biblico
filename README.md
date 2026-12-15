# Roteiro para grupo bíblico

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Fontes e exemplos](#fontes-e-exemplos) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Distribua o tempo da reunião entre leitura, observação, interpretação e aplicação.

## Rodar

Python 3.10 ou mais recente. Cada execução lê um JSON local e imprime outro JSON no terminal.

```bash
python app.py exemplo.json
python -m unittest -v
```

## Uso

Informe o tempo total e as atividades com minutos inteiros. O resultado traz horários relativos, espaço livre e as etapas que ainda precisam ser contempladas. Os textos devem poder ser representados em UTF-8. Caracteres incompletos em um JSON importado são rejeitados antes de gravar a saída.

Informe opcionalmente `hora_inicio` (HH:MM; ex.: `23:55`) para mostrar horários de relógio por atividade, sem perder os minutos relativos. O campo `hora_limite` corresponde ao horário final reservado, não ao fim da última atividade. Cada horário tem a forma `{"hora": "00:05", "dias_depois": 1}`; `dias_depois` começa em zero e aumenta a cada virada. O formato `--csv` permanece relativo. Sem o campo, o JSON mantém a estrutura original.

Para simular outro horário sem editar o JSON, acrescente `--inicio 23:55`
ao comando. Ele substitui `hora_inicio` apenas nessa execução, mantendo a
duração e a ordem das atividades. Use com JSON, `--texto` ou `--csv-horarios`.


## Fontes e exemplos

Os exemplos incluem referências bíblicas, perguntas e anotações de demonstração. Consulte o texto e o contexto em uma [tradução publicada pela Sociedade Bíblica do Brasil](https://www.sbb.org.br/traducoes-da-biblia). Para aprofundar, o catálogo da [Nova Bíblia de Estudo Almeida](https://www.sbb.org.br/nova-almeida/biblias-de-estudo/biblia-de-estudo-almeida) e o do [Comentário Bíblico Pentecostal do Novo Testamento, CPAD](https://www.cpad.com.br/comentario-biblico-pentecostal-novo-testamento-/p) ajudam a identificar edições. Registre as páginas verificadas na sua própria consulta.

## Exportação para planilha

Use `python app.py exemplo.json --csv > relatorio.csv` para exportar as etapas e os minutos da reunião. O CSV usa ponto e vírgula, conserva a ordem do relatório e inclui o cabeçalho mesmo quando a seleção está vazia. O JSON continua sendo a saída padrão.

Para levar também os horários de relógio à planilha, informe `hora_inicio`
no JSON e use `python app.py entrada.json --csv-horarios > cronograma.csv`.
Esse modo acrescenta quatro colunas: `hora_inicio`, `dia_inicio`, `hora_fim`
e `dia_fim`. O primeiro dia é 0; depois da meia-noite, o número muda para 1.
Sem `hora_inicio` a opção retorna um erro e não gera um CSV parcial.

Para compartilhar apenas uma fase, use, por exemplo,
`python app.py exemplo.json --csv --fase aplicacao`. O filtro funciona
também com `--csv-horarios`, aceita maiúsculas e acentos e conserva os
horários do roteiro inteiro. Sem atividades nessa fase, o CSV contém só
o cabeçalho. O roteiro completo é validado antes de gerar a saída.

Também é possível encadear a ferramenta com outro comando usando `-` como entrada. Exemplo em um terminal Bash:

```bash
cat exemplo.json | python app.py -
```

## Copiar ou imprimir o roteiro

Use `python app.py exemplo.json --texto` para obter um roteiro em texto,
com o intervalo de cada atividade, as fases ainda pendentes e o tempo livre.
Se o JSON incluir `hora_inicio`, a saída também mostra as horas de relógio, o
horário limite da reunião e o dia quando o roteiro atravessar a meia-noite.

Para compartilhar só a programação, use `--texto --sem-descricoes`.
A saída mantém referência, fases e horários, mas omite as descrições
das atividades. Pode ser combinada com `--fase` sem recalcular horários.

Para compartilhar só as atividades de uma fase, use
`python app.py exemplo.json --texto --fase aplicacao`. O trecho identifica a
fase e mantém os horários definidos no roteiro completo, sem incluir as outras
atividades, as fases pendentes, o horário limite ou os minutos livres. Se a
fase não tiver atividades, a saída informa isso.

## Conferir o tempo por fase

Use `python app.py exemplo.json --resumo` para ver quantos minutos foram
planejados para cada fase e quanto tempo ainda está livre. Atividades da
mesma fase são somadas, e fases sem atividades aparecem com zero minutos.
O cronograma completo continua sendo a saída padrão.

## Código e roteiro de estudo

Como manter a soma dos minutos correta quando a divisão não é exata? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).
