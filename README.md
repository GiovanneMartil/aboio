<p align="center">
  <strong>Português (Brasil)</strong> &nbsp;·&nbsp; <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="assets/banner.svg" width="100%" alt="Aboio — orquestração de agentes com lógica modal">
</p>

<p align="center">
  <strong>Qual caminho permite publicar sem revisão?</strong><br>
  O Aboio encontra o atalho antes da primeira chamada ao modelo. Durante a execução, testa premissas, verifica riscos e pausa quando precisa de você.
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&amp;logoColor=white">
  <img alt="Sem dependências externas no núcleo" src="https://img.shields.io/badge/depend%C3%AAncias-zero-287b66">
  <img alt="44 testes" src="https://img.shields.io/badge/testes-44-287b66">
  <img alt="13 métodos" src="https://img.shields.io/badge/m%C3%A9todos-13-b86122">
  <img alt="Alpha" src="https://img.shields.io/badge/status-alpha-9b453c">
</p>

<p align="center">
  <a href="#compatibilidade"><img src="assets/badges/claude.svg" alt="Claude Code"></a>
  <a href="#compatibilidade"><img src="assets/badges/openai.svg" alt="ChatGPT / Codex"></a>
  <a href="#compatibilidade"><img src="assets/badges/kimi.svg" alt="KIMI"></a>
  <a href="#compatibilidade"><img src="assets/badges/antigravity.svg" alt="Antigravity"></a>
  <a href="#compatibilidade"><img src="assets/badges/opencode.svg" alt="OpenCode"></a>
  <a href="#compatibilidade"><img src="assets/badges/deepseek.svg" alt="DeepSeek"></a>
</p>

<p align="center">
  <a href="#início-rápido">Início rápido</a> · <a href="#compatibilidade">Compatibilidade</a> · <a href="#raciocínio-adaptativo">Raciocínio</a> · <a href="#auditoria-modal">Auditoria</a> · <a href="#operação">Operação</a> · <a href="#referência">Referência</a>
</p>

**Aboio** é uma CLI em Python para coordenar agentes de conteúdo e gestão. Você descreve um fluxo em TOML, declara o que cada passo exige e entrega, e escolhe o programa que executa os prompts. A fila guarda o estado em disco e pode retomar o trabalho pelo agendador.

> No sertão brasileiro, *aboio* é o canto com que o vaqueiro conduz a boiada. Aqui, quem conduz os agentes é o fluxo.

## Início rápido

Na raiz do repositório, com **Python 3.11+**, inspecione um fluxo sem configurar conta, modelo ou chave de API.

```sh
python -m aboio auditar fluxos/revisao-semanal-gestao.toml
python -m aboio plano fluxos/revisao-semanal-gestao.toml
python -m aboio grafo fluxos/revisao-semanal-gestao.toml
```

Com a memória vazia, a auditoria retorna **zero achados**. O segundo comando mostra os métodos e as fontes candidatas. O terceiro imprime o grafo em Mermaid.

| Passo | Métodos adicionais | Entradas candidatas |
|---|---|---|
| `numeros` | Observação | Nenhuma |
| `diagnostico` | Abdução e contraindução | `numeros` |
| `cisnes` | Análise forense e contrafactual | `numeros`, `diagnostico` |
| `plano` | Planejamento reverso e pensamento sistêmico | `diagnostico`, `cisnes` |
| `decidir` | Decisão humana | Plano da semana |

Para ver um caso com falhas, rode `python -m aboio auditar fluxos/exemplos/com-brechas.toml`. O exemplo tem **13 achados** com a memória vazia e retorna código de saída `1` de propósito.

## Compatibilidade

O Aboio chama um executável local por passo. A tabela mostra como configurar cada opção. As rotas seguem a documentação dos fornecedores. Os testes do repositório usam processos locais e respostas simuladas. A autenticação e a execução real de cada fornecedor precisam ser verificadas no seu ambiente.

| Plataforma | Integração | Como o prompt chega |
|---|---|---|
| [Claude](https://code.claude.com/docs/en/cli-reference) | Claude Code | `claude -p --output-format text` via stdin |
| [ChatGPT / Codex](https://developers.openai.com/codex/noninteractive/) | Codex CLI com [login do ChatGPT](https://developers.openai.com/codex/auth/) ou chave de API | `codex exec -` via stdin, sem automatizar o site do ChatGPT |
| [KIMI](https://moonshotai.github.io/kimi-cli/en/customization/print-mode.html) | Kimi Code CLI | `kimi --quiet` via stdin, só a resposta final |
| [Antigravity](https://antigravity.google/docs/cli/headless/) | Google Antigravity CLI | `agy -p` com instrução para ler o arquivo do passo. Exige acesso de leitura. |
| [OpenCode](https://opencode.ai/docs/cli/commands/) | OpenCode CLI | `opencode run` com o prompt anexado por `--file` |
| [DeepSeek](https://api-docs.deepseek.com/quick_start/agent_integrations/opencode/) | Provedor do OpenCode | Conecte o provedor com `/connect` e escolha o modelo DeepSeek no OpenCode. |

<details>
<summary><strong>Configurar um executor em aboio.toml</strong></summary>

Copie [aboio.exemplo.toml](aboio.exemplo.toml) para `aboio.toml` se ainda não tiver configuração local. Instale e autentique o executável escolhido. Edite a seção `[runner]` existente e mantenha **um único** `comando` ativo.

```toml
[runner]
entrada = "stdin"
comando = ["claude", "-p", "--output-format", "text"]
# comando = ["codex", "exec", "-"]
# comando = ["kimi", "--quiet"]
```

Para passar um arquivo, use este bloco no lugar do anterior. O Aboio substitui `{prompt_arquivo}` pelo caminho do Markdown.

```toml
[runner]
entrada = "argumento"
comando = ["opencode", "run", "Follow the instructions in the attached file.", "--file", "{prompt_arquivo}"]
# comando = ["agy", "-p", "Read the file '{prompt_arquivo}' and follow its instructions. If unavailable, reply BLOQUEIO: arquivo indisponivel."]
```

O executor deve devolver o texto final em UTF-8 em `stdout`, enviar diagnósticos a `stderr` e terminar com código zero em caso de sucesso. Se a CLI emitir JSON ou logs misturados ao texto, use um adaptador local para extrair a resposta final. Preserve os marcadores em português.

> [!WARNING]
> O modo de impressão do KIMI, incluindo `--quiet`, aprova automaticamente chamadas de ferramentas. Restrinja as permissões do ambiente. Os portões do Aboio controlam o fluxo declarado e não isolam o processo externo.

</details>

## Raciocínio adaptativo

A **axiologia** aparece em duas decisões. Dogmas excluem caminhos proibidos. Entre as opções admissíveis, `prioridades` diz ao agente o que privilegiar. No plano semanal, a confiabilidade dos dados vem antes do impacto no gargalo e do custo de execução. Essa ordem orienta o modelo. A auditoria verifica os dogmas declarados.

O [roteador local](aboio/raciocinio.py) seleciona **até dois métodos adicionais** pelo papel e pelo contrato de cada passo. A seleção dispensa outra chamada ao modelo. `metodos = []` desativa os métodos extras. Portões humanos, comandos e efeitos externos não recebem essas instruções.

| Pergunta | Métodos disponíveis no TOML |
|---|---|
| O que observei e o que inferi sobre a intenção de alguém? | `observacional`, `comportamental` |
| O que decorre das premissas, qual padrão se repete e que causa o explicaria? | `deducao`, `inducao`, `abducao` |
| Como os participantes reagirão e que gargalo pode aparecer depois? | `estrategico`, `sistemico` |
| Que pré-requisito falta, qual é a origem do dado e o que mudaria a decisão? | `reverso`, `forense`, `contrafactual` |
| Que explicação, mecanismo de outra área ou inversão abriria um teste novo? | `contrainducao`, `analogia`, `inversao` |

### Uma hipótese rival por vez

A contraindução, inspirada no pluralismo metodológico de Paul Feyerabend, convida o agente a questionar até uma explicação que parece funcionar. No [diagnóstico semanal](fluxos/revisao-semanal-gestao.toml), ela trabalha junto com a abdução.

```text
IDEIA: faltam leads | atendimento saturado | conversão cai quando a fila cresce | comparar tempos de resposta no mesmo canal
```

A linha opcional traz **tese, alternativa, previsão e teste** em até 480 caracteres. A fila a separa da entrega e a exibe em `status`. A sugestão permanece fora dos fatos, da memória indutiva e dos próximos prompts. O fluxo aceita até um método criativo por passo de elaboração, fora das verificações e ações externas.

### Contexto e custo

Com `adaptativo = true`, a fila reúne predecessores imediatos, produtores de requisitos, fontes de regras e origens dos riscos em revisão. Use `contexto_extra` para incluir uma saída indispensável. No carrossel, o designer recebe o roteiro e o auditor recebe as quatro etapas de produção.

O limite conjunto para saídas anteriores é de **24 mil caracteres** por padrão e **48 mil** no carrossel. Uma fonte obrigatória ausente ou um excesso interrompe o passo antes da chamada. O modo anterior inclui até 12 mil caracteres de cada saída concluída.

| Caracteres por saída sintética | Carrossel | Gestão semanal |
|---:|---:|---:|
| 200 | −1,3% | +8,7% |
| 2.000 | −18,3% | −1,0% |
| 8.000 | −27,9% | −9,8% |

Execute `python -m benchmarks.contexto` para reproduzir a variação no tamanho total dos prompts em relação ao modo anterior. Em tarefas curtas, as instruções extras podem aumentar o custo de entrada. O [benchmark](benchmarks/contexto.py) mede caracteres. Tokens faturados, latência e qualidade exigem testes com modelos reais.

## Auditoria modal

Considere dois caminhos até a publicação. O primeiro passa pela revisão. O atalho pula essa etapa. Ambos chegam ao mesmo portão humano.

```mermaid
flowchart TD
    A["Pesquisa"] --> B["Roteiro"]
    B --> C["Revisão da peça"]
    A --> D["Atalho"]
    C --> E["Aprovação humana"]
    D --> E
    E --> F["Publicação"]
```

A aprovação pode estar garantida em todos os caminhos (**□**), enquanto a revisão ocorre em apenas alguns (**◇**). Se `publicar` exige `peca_auditada`, R1 aponta a brecha. Se um risco chega à publicação sem controle, R9 mostra o caminho descoberto mais curto.

O motor calcula a interseção e a união dos fatos dos predecessores até atingir um ponto fixo. A análise cobre a estrutura declarada. A veracidade das fontes e a qualidade do conteúdo continuam dependendo de revisão.

<details>
<summary><strong>Camadas de crença e memória indutiva</strong></summary>

![Camadas de crença](assets/crencas.svg)

| Camada | Exemplo | Tratamento |
|---|---|---|
| Dogma | Publicar exige aprovação | Uma violação bloqueia o início mesmo com `--forcar`. |
| Axioma | O público está no Instagram | O passo `testado_por` pode refutar a premissa. A fila pausa, remove o fato e lista os passos afetados. |
| Teorema | Todos os caminhos passam pela revisão | O motor deriva a propriedade do grafo. |
| Hipótese | Um carrossel denso atinge 2% de salvamentos em 48 h | O analista compara a métrica com a meta. |
| Evidência | Relatório com origem e período | O agente deve citar a fonte. |
| Suposição | Uma afirmação sem fonte | O agente deve sinalizar a lacuna. |

A [memória](aboio/inducao.py) registra vereditos em `estado/memoria.jsonl`. A confiança usa suavização de Laplace com meia-vida de 60 dias. A prioridade de teste multiplica o número de passos afetados por `1 − confiança`. Um histórico favorável nunca transforma uma premissa em dogma automaticamente.

</details>

<details>
<summary><strong>Regras de auditoria e diagramas</strong></summary>

| Regra | O que detecta |
|---|---|
| R0 | Passo inalcançável |
| R1 / R2 | Requisito ausente em algum caminho ou impossível em todos |
| R3 | Objetivo ausente ao fim de um caminho |
| R5 | Nenhum passo verifica o risco |
| R6 | Efeito externo sem aprovação garantida ou permitido em modo ausente |
| R7 | Violação de regra ou dogma declarado |
| R8 | Ciclo sem saída alcançável |
| R9 | Caminho até um efeito externo sem verificação do risco |
| R10 | Fato produzido e nunca usado |
| R11 | Premissa sem teste alcançável |
| R12 / R13 | Premissas frágeis ou consolidadas e riscos recorrentes |

Achados altos impedem o início normal. Os dogmas de R6, R7 e R8 continuam valendo com `--forcar`. Uma verificação declarada no próprio passo conta para R9. Para evitar um efeito irreversível, faça a checagem **antes** de executá-lo.

![Mundos possíveis e caminhos de publicação](assets/kripke.svg)

![Interseção e união de fatos](assets/tabela-verdade.svg)

![Ponto fixo em um ciclo](assets/ponto-fixo.svg)

![Obrigações, proibições e permissões](assets/quadrado-deontico.svg)

![Raio de queda de uma premissa refutada](assets/raio-de-queda.svg)

</details>

## Operação

### Fluxos incluídos

| Fluxo | Resultado | Modo |
|---|---|---|
| [Carrossel semanal](fluxos/carrossel-semanal.toml) | Pesquisa, pauta, roteiro, arte, auditoria, aprovação, publicação e métricas após 48 h | Adaptativo |
| [Revisão de gestão](fluxos/revisao-semanal-gestao.toml) | Diagnóstico, riscos e plano de até três frentes para decisão humana | Adaptativo |
| [Radar de tendências](fluxos/radar-tendencias.toml) | Oportunidades auditadas para você escolher | Histórico completo por passo, com corte |
| [Máquina vigiada](fluxos/maquina-vigiada.toml) | Compara o Windows com uma referência local pelo [LazaScope](https://github.com/kimineechan/LazaScope) e revisa as mudanças | Comando e auditor |

### Ensaiar sem modelo

Na raiz do projeto, use o arquivo de exemplo com o executor vazio. No PowerShell, o trecho abaixo retoma apenas a execução recém-criada.

```powershell
python -m aboio --config aboio.exemplo.toml auditar fluxos/radar-tendencias.toml
$id = python -m aboio --config aboio.exemplo.toml iniciar fluxos/radar-tendencias.toml --tema "Leilões de imóveis"
python -m aboio --config aboio.exemplo.toml retomar --execucao $id --off
python -m aboio --config aboio.exemplo.toml status
```

Leia os prompts em `estado/<id>/prompts/`. O ensaio grava respostas simuladas e avança a fila. Inicie uma **nova execução** ao conectar um modelo. Um `comando` definido no próprio passo continua sendo executado mesmo com o executor global vazio.

### Executar e retomar

Em produção, use a configuração local e confira as permissões das ferramentas. Substitua `ID` pelo identificador de uma execução real.

| Comando | Uso |
|---|---|
| `python -m aboio iniciar fluxos/radar-tendencias.toml --tema "IA"` | Audita, cria a execução e retorna o ID. |
| `python -m aboio retomar --execucao ID --off` | Roda apenas passos liberados para sua ausência. |
| `python -m aboio status` | Mostra pendências e hipóteses criativas. |
| `python -m aboio aprovar ID decidir --nota "Opção 2"` | Registra sua escolha após ler o material. Só vale para portão humano pronto. |
| `python -m aboio reabrir ID curral` | Reabre a revisão após corrigir o motivo do bloqueio. |
| `python -m aboio retomar --execucao ID` | Continua com você presente. Pode executar ações externas já liberadas. |
| `python -m aboio inducao` | Resume os vereditos das execuções anteriores. |
| `python -m aboio agendar --cada 30` | Imprime o comando para o Agendador de Tarefas do Windows. |

A fila mantém `estado.json`, `prompts/` e `saidas/` por execução. Um agendador pode chamar `retomar --off` sem manter um modelo ativo entre rodadas. `offline = true` significa que o passo pode rodar sem o operador. Ele ainda pode precisar de rede. Os [avisos](aboio/aviso.py) aceitam Windows, ntfy, Telegram e webhook.

**Quando a fila para.** `BLOQUEIO:`, `RISCO nome: FALHA` e `AXIOMA A1: REFUTADO` suspendem o avanço. Em modo adaptativo com executor real, a falta de veredito obrigatório também bloqueia. Se o responsável pelo teste refutar um axioma, revise a premissa e inicie uma nova execução.

## Referência

<details>
<summary><strong>Exemplo mínimo de fluxo adaptativo</strong></summary>

Salve como `fluxos/meu-fluxo.toml` e rode `python -m aboio auditar fluxos/meu-fluxo.toml`.

```toml
[fluxo]
nome = "meu-fluxo"
inicio = "pesquisa"
objetivo = ["pauta_revisada"]
adaptativo = true
limite_contexto = 24000
prioridades = ["fidelidade à fonte", "utilidade"]

[[axioma]]
id = "A1"
afirma = "amostra_representativa"
testado_por = "pesquisa"

[[dogma]]
id = "D1"
se = "pauta_revisada"
entao_antes = ["fonte_citada"]

[[passo]]
id = "pesquisa"
agente = "pesquisador"
descricao = "Confira a amostra e cite as fontes."
requer = ["amostra_representativa"]
produz = ["fonte_citada"]
riscos = ["vies_de_amostra"]
offline = true
proximos = ["pauta"]

[[passo]]
id = "pauta"
agente = "estrategista"
descricao = "Proponha uma pauta e um teste."
metodos = ["abducao", "analogia"]
requer = ["fonte_citada"]
produz = ["pauta"]
offline = true
proximos = ["curral"]

[[passo]]
id = "curral"
agente = "auditor"
descricao = "Revise a pauta e verifique a origem da amostra."
requer = ["pauta", "fonte_citada"]
verifica = ["vies_de_amostra"]
produz = ["pauta_revisada"]
offline = true
```

</details>

### Arquitetura

```mermaid
flowchart TD
    T["TOML"] --> M["modal.py · auditoria"]
    M -->|Liberado| Q["fila.py · execução em disco"]
    Q --> R["raciocinio.py · métodos e fontes"]
    R --> X["Executor local"]
    X --> V{"Veredito"}
    V -->|Avançar| Q
    V -->|Pausar| N["aviso.py · operador"]
    V --> I["inducao.py · memória"]
    I -->|Histórico| A["Relatório de auditoria"]
    M --> A
```

O [núcleo](aboio/) usa apenas a biblioteca padrão. Os [oito papéis](agentes/) compartilham [regras comuns](agentes/_base.md). Ferramentas citadas nos fluxos, como Publora e LazaScope, precisam estar disponíveis no ambiente do executor. Rode `python -m unittest discover -s tests` para verificar a instalação.

**Documentação** · [Raciocínio adaptativo](docs/raciocinio.md) · [Crenças e inferências](docs/pensamento.md) · [Regras modais](docs/logica-modal.md) · [Protocolo de revisão](docs/curral.md) · [Integrações](docs/integracoes.md) · [Skill do Aboio](skills/aboio/SKILL.md)

### Créditos e inspiração

[last30days-skill](https://github.com/mvanhorn/last30days-skill) · [jev-social](https://github.com/socai-io/jev-social) · [instagram-skills](https://github.com/sergebulaev/instagram-skills) · [instagram-scraper](https://github.com/drawrowfly/instagram-scraper) · [Impeccable](https://github.com/pbakaus/impeccable) · [sleepy-agent](https://github.com/Shadow-Alex/sleepy-agent) · [ponytail](https://github.com/DietrichGebert/ponytail) · [LazaScope](https://github.com/kimineechan/LazaScope) · [herdr-jev](https://github.com/flaviomartil/herdr-jev).

Ícones das badges por [LobeHub](https://github.com/lobehub/lobe-icons), sob [licença MIT](assets/badges/LICENSE). As marcas pertencem aos respectivos titulares.
