# Roteiro para grupo bíblico

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Fontes e exemplos](#fontes-e-exemplos) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Versão local 0.1.0. Distribua o tempo da reunião entre leitura, observação, interpretação e aplicação.

## Rodar

Use Python 3.10 ou mais recente, sem dependências externas. Execute os
comandos na raiz do clone. O primeiro monta o roteiro do exemplo; o segundo
roda os testes.

```bash
python app.py exemplo.json
python -m unittest -v
```

No exemplo, a reunião reserva 45 minutos, distribui 40 entre as atividades
e deixa 5 minutos livres. O programa não grava nem modifica a entrada.

## Uso

Informe o tempo total e as atividades com minutos inteiros. O resultado traz horários relativos, espaço livre e as etapas que ainda precisam ser contempladas. Os textos devem poder ser representados em UTF-8. Caracteres incompletos em um JSON importado são rejeitados antes de gravar a saída.

Informe opcionalmente `hora_inicio` (HH:MM; ex.: `23:55`) para mostrar horários de relógio por atividade, sem perder os minutos relativos. O campo `hora_limite` corresponde ao horário final reservado, não ao fim da última atividade. Cada horário tem a forma `{"hora": "00:05", "dias_depois": 1}`; `dias_depois` começa em zero e aumenta a cada virada. O formato `--csv` permanece relativo. Sem o campo, o JSON mantém a estrutura original.

Para simular outro horário sem editar o JSON, acrescente `--inicio 23:55`
ao comando. Ele substitui `hora_inicio` apenas nessa execução, mantendo a
duração e a ordem das atividades. Use com JSON, `--texto` ou `--csv-horarios`.


## Como o roteiro é montado

```mermaid
flowchart TD
    subgraph entradas["Entrada local"]
        arquivo("Cenário JSON<br/>exemplo.json")
        stdin("Entrada padrão<br/>app.py · argumento -")
    end
    subgraph interface["Comando e validação"]
        cli("Leitura regular limitada e opções<br/>app.py · main / abrir_arquivo_regular")
    end
    subgraph dominio["Planejamento"]
        agenda("Fases e horários<br/>app.py · run")
    end
    subgraph formatos["Saída no terminal"]
        json("Agenda ou resumo JSON<br/>app.py · resumir / main")
        roteiro("Roteiro em texto<br/>app.py · escrever_texto")
        csv("Planilha CSV<br/>relatorio_csv.py · escrever_csv")
    end
    arquivo -->|lê arquivo| cli
    stdin -->|lê fluxo| cli
    cli -->|entrega cenário validado na leitura| agenda
    agenda -->|devolve agenda calculada| cli
    cli -->|serializa agenda ou totais| json
    cli -->|formata roteiro| roteiro
    cli -->|formata linhas| csv

    classDef entrada fill:#DCECFB,stroke:#587B9A,color:#172C42,stroke-width:1px
    classDef comando fill:#DDF2E6,stroke:#498467,color:#193B2C,stroke-width:1px
    classDef calculo fill:#FBE8D7,stroke:#A07146,color:#462D1A,stroke-width:1px
    classDef resultado fill:#F7DFE8,stroke:#9B6280,color:#43243A,stroke-width:1px
    class arquivo,stdin entrada
    class cli comando
    class agenda calculo
    class json,roteiro,csv resultado
    style entradas fill:#F0F7FD,stroke:#587B9A,color:#172C42,rx:12,ry:12
    style interface fill:#EFF8F2,stroke:#498467,color:#193B2C,rx:12,ry:12
    style dominio fill:#FFF4E8,stroke:#A07146,color:#462D1A,rx:12,ry:12
    style formatos fill:#FDF1F5,stroke:#9B6280,color:#43243A,rx:12,ry:12
```

Fontes do mapa: [cenário de exemplo](exemplo.json), [comando e
cálculo](app.py) e [saída CSV](relatorio_csv.py).

O [programa de linha de comando](app.py) calcula a agenda completa antes de
filtrar uma fase para compartilhar. Assim, o recorte mantém os horários
originais. O [exportador CSV](relatorio_csv.py) formata o resultado que recebe,
sem recalcular horários. O arquivo de entrada não é alterado.

## Fontes e exemplos

Os exemplos incluem referências bíblicas, perguntas e anotações de demonstração. Consulte o texto e o contexto em uma [tradução publicada pela Sociedade Bíblica do Brasil](https://www.sbb.org.br/traducoes-da-biblia). Para aprofundar, o catálogo da [Nova Bíblia de Estudo Almeida](https://www.sbb.org.br/nova-almeida/biblias-de-estudo/biblia-de-estudo-almeida) e o do [Comentário Bíblico Pentecostal do Novo Testamento, CPAD](https://www.cpad.com.br/comentario-biblico-pentecostal-novo-testamento-/p) ajudam a identificar edições. Registre as páginas verificadas na sua própria consulta.

## Exportação para planilha

Use `python app.py exemplo.json --csv > relatorio.csv` para exportar as etapas e os minutos da reunião. O CSV usa ponto e vírgula, conserva a ordem do relatório e inclui o cabeçalho mesmo quando a seleção está vazia. O JSON continua sendo a saída padrão.

Para conferir os horários de relógio diretamente em um clone limpo, rode:

```bash
python app.py exemplo.json --inicio 23:55 --csv-horarios
```

A leitura começa às 23:55 no dia 0 e termina às 00:02 no dia 1.
Esse modo acrescenta quatro colunas: `hora_inicio`, `dia_inicio`, `hora_fim`
e `dia_fim`. O CSV sai no terminal; acrescente `> cronograma.csv` se quiser
salvar em um arquivo (a substituição de um arquivo existente é feita pelo
terminal). Se preferir, informe `hora_inicio` no seu JSON em vez de
`--inicio`. Sem uma hora de início fornecida por uma dessas duas formas,
o comando retorna erro e não emite CSV parcial.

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

Para compartilhar só a programação, use `--texto --sem-descricoes`. Em CSV, a
mesma opção remove a coluna `descricao` inteira, mantendo os intervalos, a
virada de dia e o filtro por fase. Exemplo com horários de relógio:

```bash
python app.py exemplo.json --inicio 23:55 --csv-horarios --sem-descricoes
```
A saída mantém referência, fases e horários, mas omite as descrições
das atividades. Pode ser combinada com `--fase` sem recalcular horários.

Para compartilhar só as atividades de uma fase, use
`python app.py exemplo.json --texto --fase aplicacao`. O trecho identifica a
fase e mantém os horários definidos no roteiro completo, sem incluir as outras
atividades, as fases pendentes, o horário limite ou os minutos livres. Se a
fase não tiver atividades, a saída informa isso.

## Conferir o tempo por fase

Para validar o roteiro completo sem imprimir a agenda, use
`python app.py exemplo.json --validar` ou passe `-` para ler da entrada
padrão. Se for válido, o comando termina com código 0 e não imprime nada;
se houver erro, retorna 2 e mostra o diagnóstico no terminal. A validação
aceita simulação de início ou duração, reserva e exigência de fases
completas. Não altera o arquivo nem combina com modos de saída ou recortes
de apresentação.

Use `python app.py exemplo.json --resumo` para ver quantos minutos foram
planejados para cada fase e quanto tempo ainda está livre. Atividades da
mesma fase são somadas, e fases sem atividades aparecem com zero minutos.
O cronograma completo continua sendo a saída padrão.

## Simular a duração da reunião

`python app.py exemplo.json --simular-minutos 50 --resumo` mantém os
40 minutos de atividades e mostra 10 livres, sem editar o arquivo. Se o novo
limite for 39 minutos, o comando retorna código 2 sem emitir relatório, em
vez de encurtar automaticamente uma atividade. Em saídas com relógio, a
simulação muda o horário limite, mas não os horários das atividades.


Para garantir tempo livre para imprevistos, use
`python app.py exemplo.json --resumo --reservar-minutos 5`. A reserva não
acrescenta uma atividade nem muda a duração. Se não couber, a CLI sai com
código 2 e não emite relatório. A checagem considera o roteiro inteiro,
mesmo com `--fase`, e respeita a duração de `--simular-minutos` quando usada.

## Exigir as quatro fases antes de compartilhar

`python app.py exemplo.json --exigir-fases-completas --resumo` gera o resumo
com 40 minutos planejados e 5 livres. Se faltar leitura, observação,
interpretação ou aplicação, a opção lista as fases pendentes no erro, retorna
código 2 e não imprime relatório. Sem a opção, roteiros parciais continuam
aceitos. A checagem usa o roteiro inteiro, mesmo ao exportar só uma fase.

## Pacote local e privacidade

```bash
python app.py --version
python -m unittest discover -v
python tools/build_source_release.py roteiro-grupo-biblico-0.1.0.zip
```

O ZIP inclui fontes, documentação, exemplo e testes, por lista explícita.
Duas construções na mesma revisão produzem bytes idênticos. O teste extrai
o pacote, exercita os formatos JSON, texto e CSV em uma pasta independente,
verifica os hashes da entrada e recusa sobrescrita. Requer apenas Python
3.10+. Para retornar à versão anterior, preserve o ZIP anterior e extraia
em outra pasta.

Não há rede, banco de dados nem gravação da entrada. Arquivos devem ser
regulares; links simbólicos para arquivos regulares continuam aceitos.
Em POSIX, a abertura não bloqueante evita espera por escritor em FIFO.
Use `-` para ler um fluxo explicitamente. O limite é de 1 MB; erros
de acesso e campos JSON repetidos não imprimem caminhos ou chaves.
Evite modificar a entrada durante a leitura: não há snapshot transacional.
O redirecionamento do terminal pode sobrescrever arquivos; escolha outra
saída. Descrições podem conter dados privados: use `--sem-descricoes`
para omiti-las e revise também o campo referência antes de compartilhar.

A licença autoral não está declarada. O pacote é somente para validação
privada do proprietário; não autoriza redistribuição comercial. Os exemplos
não incluem texto de traduções ou comentários de terceiros.

## Código e roteiro de estudo

Como manter a soma dos minutos correta quando a divisão não é exata? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).
