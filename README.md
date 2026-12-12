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
  <img alt="45 testes" src="https://img.shields.io/badge/testes-45-287b66">
  <img alt="13 métodos" src="https://img.shields.io/badge/m%C3%A9todos-13-b86122">
  <img alt="Lógica modal" src="https://img.shields.io/badge/l%C3%B3gica-%E2%96%A1%20%E2%97%87%20O%20K-b86122">
  <img alt="Auditoria R0–R13" src="https://img.shields.io/badge/auditoria-R0%E2%80%93R13-b86122">
  <img alt="Licença MIT" src="https://img.shields.io/badge/licen%C3%A7a-MIT-287b66">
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
  <a href="#por-que-existe">Por quê</a> · <a href="#início-rápido">Início rápido</a> · <a href="#compatibilidade">Compatibilidade</a> · <a href="#como-o-aboio-pensa">Como pensa</a> · <a href="#raciocínio-adaptativo">Raciocínio</a> · <a href="#auditoria-modal">Auditoria</a> · <a href="#a-lógica-em-diagramas">Diagramas</a> · <a href="#o-vigia-trabalhar-com-você-off">Vigia</a> · <a href="#garantias">Garantias</a> · <a href="#referência">Referência</a>
</p>

**Aboio** é uma CLI em Python para coordenar agentes de conteúdo e gestão. Você descreve um fluxo em TOML, declara o que cada passo exige e entrega, e escolhe o programa que executa os prompts. A fila guarda o estado em disco e pode retomar o trabalho pelo agendador.

> No sertão brasileiro, *aboio* é o canto com que o vaqueiro conduz a boiada. Aqui, quem conduz os agentes é o fluxo.

## Por que existe

Operação de conteúdo e gestão com agentes costuma falhar de três jeitos, e nenhum deles é o modelo escrevendo mal:

1. **A brecha no caminho torto.** O fluxo feliz tem revisão, mas existe um atalho (retrabalho, pressa, ramo esquecido) que chega à publicação sem ela.
2. **A premissa invisível.** "O público está no Instagram", "os números da semana estão certos". Ninguém escreveu, ninguém testou, e o plano inteiro está em cima dela.
3. **O agente sozinho.** Você sai, o agente continua, e ou para sem avisar ou faz o que não devia: publica, gira em laço a noite toda, ou roda numa máquina que mudou sem ninguém ver.

O Aboio ataca os três: **prova** o fluxo antes de rodar, **declara** cada crença com o peso certo e **vigia** a execução, avisando quando precisa de você.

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

## Como o aboio pensa

<p align="center">
  <img src="assets/crencas.svg" width="88%" alt="Camadas de crença: dogma, axioma, teorema, hipótese, evidência e suposição">
</p>

Todo fluxo carrega crenças. O Aboio obriga a dizer **de que tipo** cada uma é, porque cada tipo muda de um jeito e falha de um jeito:

| Camada | Exemplo | Quem muda | Se falhar |
|---|---|---|---|
| **Dogma** | Nada vai a público sem o seu ok | Só você, editando o TOML | O fluxo não inicia. Nem `--forcar` passa. |
| **Axioma** | O público que compra está no Instagram | A evidência: o passo `testado_por` | A fila para, o fato sai da base e o aviso mostra o **raio de queda** |
| **Teorema** | `peca_auditada` vale em todo caminho até `publicar` | Ninguém: o motor deriva | Vira brecha (R1) ou passo impossível (R2) |
| **Hipótese** | Carrossel denso dá ≥ 2% de salvamento em 48 h | O número | Aciona o kill-switch; a retro propõe ajuste no fluxo |
| **Evidência (K)** | Relatório com origem e período | É registro | Sem fonte, é rebaixada a suposição |
| **Suposição** | Uma afirmação sem fonte | Ninguém assume sem marcar | O agente sinaliza `[suposição]` e o curral caça as não marcadas |

**Dogma ou axioma?** O critério é o custo do erro, não a confiança. Se errar é irreversível, caro ou fere regra externa (conselho profissional, publicidade, proteção de dados, termos da plataforma), é dogma. Se é reversível e barato de detectar, é axioma: assuma para andar rápido, mas diga quem testa. Axioma sem teste vira dogma por preguiça, e o motor acusa (R11).

### O ciclo de cada agente

Cada agente recebe um prompt montado com as regras comuns, o papel, as crenças em vigor, as saídas anteriores e o contrato do passo, e segue sempre o mesmo ciclo:

```mermaid
flowchart LR
    A["crenças +<br/>fatos garantidos"] --> B["mapeia variáveis<br/>□ ◇ O P K ¬K"]
    B --> C{"viola<br/>dogma?"}
    C -- sim --> X["BLOQUEIO"]
    C -- não --> D["entrega mínima<br/>completa"]
    D --> E["testa axiomas<br/>MANTIDO / REFUTADO"]
    E --> F["verifica riscos<br/>OK / FALHA"]
    F --> G["fatos entregues"]
```

O mapeamento vem **antes** da produção de propósito: quem começa escrevendo defende o que escreveu, e quem começa listando premissas ainda consegue mudar de ideia.

| Variável | Pergunta que o agente responde antes de produzir |
|---|---|
| **□ necessário** | O que precisa ser verdade para este passo dar certo? |
| **◇ possível falha** | O que pode dar errado, mesmo improvável? |
| **O obrigatório** | Que regra externa se aplica? |
| **P permitido** | O que posso fazer sozinho, sem aprovação? |
| **K evidência** | O que sei com fonte e o que é `[suposição]`? |
| **¬K ponto cego** | O que ninguém no fluxo está olhando? |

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

### Os caminhos lógicos

O motor e os agentes usam poucas formas de inferência, cada uma num lugar. A versão longa, com o rastro completo de um carrossel, está em [docs/pensamento.md](docs/pensamento.md).

**Modus ponens: andar.** Um passo só roda quando cada proposição que ele `requer` está na base de fatos. Nada roda "porque parece pronto".

**□ e ◇: achar a brecha.** No diagrama acima, em `publicar` vale ◇peca_auditada (pelo ramo da revisão) mas não □peca_auditada (o atalho não passa por ela). Logo ◇¬peca_auditada: **existe um futuro em que se publica sem auditoria.** Como □ é interseção e ◇ é união por ponto fixo, ciclos também fecham.

**Deôntica: o que é obrigatório.** O(aprovado_humano) antes de todo efeito externo, F(externo ∧ offline). A checagem usa □: o obrigatório tem de valer em todo caminho, não só no feliz.

**Epistêmica: quem sabe.** ◇r ∧ ¬K(r) é **ponto cego**: o risco pode acontecer e nenhum passo o verifica. K(r) só depois de publicar é **verificação tardia**: não é revisão, é autópsia.

**Modus tollens em cadeia: recuar.** Se um axioma cai, tudo que dependia dele perde a base. O motor calcula o **raio de queda** antes de rodar (para você ver quais premissas seguram mais peso) e durante (para dizer exatamente o que parou):

```text
AXIOMA A1: REFUTADO público migrou para o TikTok
→ BLOQUEIO: axioma refutado (A1); caem: curral, design, estrategia, metricas, pesquisa, portao, publicar, roteiro
```

**Abdução e redução ao absurdo: o curral.** O auditor assume que a peça foi publicada **e deu errado**, procura o caminho mais curto até isso e propõe a variável escondida que ninguém pôs no fluxo. Protocolo em [docs/curral.md](docs/curral.md).

### A lógica em diagramas

<table>
<tr>
<td width="50%"><img src="assets/kripke.svg" alt="O fluxo como modelo de Kripke"><br><sub><b>Kripke.</b> Um passo vira um mundo por caminho; □ pergunta "em todos?", ◇ "em algum?".</sub></td>
<td width="50%"><img src="assets/tabela-verdade.svg" alt="Tabela-verdade de necessário e possível"><br><sub><b>Tabela-verdade.</b> □ é ∧ dos antecessores, ◇ é ∨: garantido, brecha ou impossível.</sub></td>
</tr>
<tr>
<td width="50%"><img src="assets/ponto-fixo.svg" alt="Ponto fixo num fluxo com laço"><br><sub><b>Ponto fixo.</b> Como o motor fecha laços: □ encolhe, ◇ cresce, até nada mudar.</sub></td>
<td width="50%"><img src="assets/quadrado-deontico.svg" alt="Quadrado deôntico"><br><sub><b>Quadrado deôntico.</b> Obrigatório, proibido, permitido e "pode deixar", com onde cada um mora.</sub></td>
</tr>
<tr>
<td colspan="2"><img src="assets/raio-de-queda.svg" alt="Raio de queda por modus tollens"><br><sub><b>Raio de queda.</b> Axioma refutado derruba em cadeia tudo que dependia dele, e mostra qual premissa testar primeiro.</sub></td>
</tr>
</table>

### Dedução, indução e abdução

| Método | No Aboio | Formalizado? |
|---|---|---|
| **Dedução** | modus ponens, □/◇ por ponto fixo, deôntica, modus tollens, redução ao absurdo | ✅ no código |
| **Abdução** | variável escondida e pré-mortem do auditor; `abducao` no roteador de métodos | 🟡 no método do agente |
| **Indução** | memória de todos os testes de axioma e risco; confiança por Laplace com decaimento; R12, R13 e prioridade de teste | ✅ no código |

A [memória](aboio/inducao.py) fecha o ciclo: a cada execução, todo `AXIOMA …: MANTIDO/REFUTADO` e `RISCO …: OK/FALHA` vira um caso em `estado/memoria.jsonl`. A confiança usa suavização de Laplace com meia-vida de 60 dias. A auditoria passa a dizer qual premissa está frágil, qual risco virou padrão e **qual axioma testar primeiro** (raio de queda × `1 − confiança`):

```text
| Axioma | Casos | Mantido / refutado | Confiança | Raio | Prioridade | Veredito    |
| A2     | 4     | 1 / 3              | 0.32      | 7    | 4.8        | frágil      |
| A1     | 6     | 6 / 0              | 0.85      | 8    | 1.2        | consolidado |
```

A indução nunca promove nada a dogma sozinha: dogma depende do custo do erro, não da frequência do acerto.

### As regras da auditoria

| Regra | Fórmula | Pega | Dogma? |
|---|---|---|---|
| R0 inalcançável | ¬◇alcança(s) | passo que nenhum caminho alcança | |
| R1 brecha | ◇¬p em s | um ramo chega sem o requisito | |
| R2 impossível | ¬◇p em s | requisito que ninguém produz | |
| R3 objetivo | ¬□(fim → g) | fluxo pode acabar sem o objetivo | |
| R5 ponto cego | ◇r ∧ ¬K(r) | risco que ninguém verifica | |
| R6 deôntico | O(aprovado_humano) | externo sem o seu ok | ✅ |
| R6 offline | □(offline → ¬externo) | agente sozinho publicando | ✅ |
| R7 dogma / regra | □(se → antes) | crença declarada violada | ✅ / — |
| R8 laço | □◇laço ∧ ¬◇fim | laço sem saída | ✅ |
| R9 tardia | ◇(externo ∧ ¬K(r)) | ramo que chega ao efeito sem verificar o risco | |
| R10 desperdício | p ∧ ¬◇uso(p) | produção que ninguém usa | |
| R11 axioma | □a ∧ ¬◇teste(a) | premissa sem teste | |
| R12 indução | P(a) da memória | axioma frágil ou consolidado | |
| R13 recorrente | P(r) da memória | risco que virou padrão | |

Achados altos impedem o início normal. Os dogmas de R6, R7 e R8 continuam valendo com `--forcar`. Uma verificação declarada no próprio passo conta para R9. Para evitar um efeito irreversível, faça a checagem **antes** de executá-lo. Tabela completa em [docs/logica-modal.md](docs/logica-modal.md).

## Operação

### Fluxos incluídos

| Fluxo | Resultado | Modo |
|---|---|---|
| [Carrossel semanal](fluxos/carrossel-semanal.toml) | Pesquisa, pauta, roteiro, arte, auditoria, aprovação, publicação e métricas após 48 h | Adaptativo |
| [Revisão de gestão](fluxos/revisao-semanal-gestao.toml) | Diagnóstico, riscos e plano de até três frentes para decisão humana | Adaptativo |
| [Radar de tendências](fluxos/radar-tendencias.toml) | Oportunidades auditadas para você escolher | Histórico completo por passo, com corte |
| [Máquina vigiada](fluxos/maquina-vigiada.toml) | Compara o Windows com uma referência local pelo [LazaScope](https://github.com/kimineechan/LazaScope) e revisa as mudanças | Comando e auditor |

| Fluxo | Dogma | Axiomas testados |
|---|---|---|
| Carrossel semanal | D1: nada publicado sem aprovação, fonte e peça auditada | A1 público no Instagram · A2 conteúdo denso gera salvamento |
| Revisão de gestão | D1: nenhum plano sem riscos mapeados | A1 os números são confiáveis |
| Radar de tendências | só os embutidos | A1 30 dias bastam |
| Máquina vigiada | D1: sem retrato da máquina, sem liberação | A1 o retrato base é confiável |

Para ver a auditoria pegando falhas, rode o [exemplo com brechas](fluxos/exemplos/com-brechas.toml).

### Agentes

| Agente | Faz | Ferramentas públicas |
|---|---|---|
| [pesquisador](agentes/pesquisador.md) | O que está acontecendo, com fonte | last30days, jev-social, instagram-skills, instagram-scraper, sharp-search |
| [estrategista](agentes/estrategista.md) | Tese, hipótese, kill-switch, pauta | métodos do roteador + suas skills |
| [roteirista](agentes/roteirista.md) | A peça no tom da marca | `ig-*` das instagram-skills |
| [designer](agentes/designer.md) | A arte sem cara de IA | Impeccable |
| [auditor](agentes/auditor.md) | O curral: brechas, pontos cegos, pré-mortem | [protocolo do curral](docs/curral.md) |
| [publicador](agentes/publicador.md) | Exatamente o aprovado, nada além | Publora |
| [analista](agentes/analista.md) | Métrica, veredito, retro em TOML | Publora, ig-audience-insights |
| [ferramenta](agentes/ferramenta.md) | Passo determinístico, sem modelo | `comando` do passo (ex.: lazascope-cli) |

Suas skills privadas e regras de marca ficam em `agentes/local/<papel>.md`, fora do git. A fila junta esse arquivo ao papel público no prompt ([como funciona](agentes/LOCAL.md)).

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

### O vigia: trabalhar com você off

```mermaid
sequenceDiagram
    autonumber
    participant T as Agendador (30 min)
    participant F as Fila
    participant A as Agente
    participant V as Você
    T->>F: retomar --off
    F->>F: lock · passos prontos e offline
    F->>A: prompt do passo
    A-->>F: entrega + MANTIDO/REFUTADO + RISCO OK/FALHA
    alt tudo ok
        F->>F: grava fatos · segue
    else bloqueio, axioma refutado ou portão humano
        F->>V: aviso (toast · celular)
        V->>F: aboio aprovar / reabrir
    end
    Note over F,V: efeito externo nunca roda com você off (dogma)
```

- **Sem gastar token esperando.** Nada fica acordado: o agendador acorda a fila, ela roda o que está pronto e dorme. A ideia vem do [sleepy-agent](https://github.com/Shadow-Alex/sleepy-agent), levada para Windows e para qualquer CLI.
- **Espera programada.** `apos_h = 48` faz o analista ler as métricas dois dias depois de publicar, sem ninguém lembrar.
- **Disciplina [ponytail](https://github.com/DietrichGebert/ponytail).** Todo agente entrega a menor coisa completa: sem extra, sem reescrever o colega.
- **Máquina vigiada.** Antes de deixar agentes sozinhos, o fluxo `maquina-vigiada` usa o [LazaScope](https://github.com/kimineechan/LazaScope), só leitura, para comparar a máquina com um retrato base: o que passou a iniciar sozinho, o que conecta e que proteção caiu.

### Ciclo de vida de um passo

```mermaid
stateDiagram-v2
    [*] --> pendente
    pendente --> rodando: requer ⊆ fatos
    pendente --> aguardando_humano: agente = humano, ou você off e passo não-offline
    rodando --> feito: saída ok
    rodando --> aguardando_humano: BLOQUEIO · RISCO FALHA · AXIOMA REFUTADO
    rodando --> pendente: falha técnica (nova tentativa)
    rodando --> falhou: tentativas esgotadas
    aguardando_humano --> feito: aboio aprovar
    aguardando_humano --> pendente: aboio reabrir
    pendente --> pulado: nenhum caminho chegou
    feito --> [*]
```

## Garantias

- **Nada externo com você off.** Dogma embutido: o fluxo não inicia se o desenho permitir, e a fila para no portão.
- **Toda premissa tem dono.** Axioma sem teste aparece no relatório (R11), e axioma refutado para a fila com o raio de queda.
- **Aprende entre execuções.** A memória indutiva acusa premissa frágil (R12) e risco recorrente (R13) e ordena os testes por prioridade.
- **Todo bloqueio avisa.** `BLOQUEIO:`, `RISCO ...: FALHA` e `AXIOMA ...: REFUTADO` param o passo e mandam aviso.
- **Um vigia por vez.** Lock em disco, novas tentativas com espera e desistência registrada.
- **Estado legível.** `estado/<execucao>/estado.json`, `prompts/` e `saidas/`, com histórico de cada evento.
- **Só biblioteca padrão.** Python 3.11+, sem `pip install`.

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

As três fases em detalhe:

```mermaid
flowchart TB
    subgraph prova["1 · Prova (antes de rodar)"]
        TOML["fluxos/*.toml<br/>passos · dogmas · axiomas"] --> MOTOR["modal.py · dedução<br/>□ ◇ por ponto fixo · R0–R11"]
        MEM["inducao.py · indução<br/>memoria.jsonl · R12–R13"] --> REL
        MOTOR --> REL["relatório<br/>brechas · raio de queda · prioridade de teste"]
    end
    subgraph execucao["2 · Execução (fila em disco)"]
        FILA["fila.py<br/>estado.json por execução"] --> PROMPT["raciocinio.py + prompt<br/>_base + papel + local + crenças + fontes"]
        PROMPT --> RUNNER["executor local<br/>Claude · Codex · Kimi · Antigravity · OpenCode"]
        RUNNER --> FILA
    end
    subgraph vigia["3 · Vigia (você off)"]
        AGENDA["Agendador de Tarefas<br/>retomar --off"] --> FILA
        FILA --> AVISO["aviso.py<br/>toast · ntfy · Telegram · webhook"]
    end
    MOTOR -- "recusa se dogma violado" --> FILA
    FILA -- "MANTIDO/REFUTADO · OK/FALHA" --> MEM
    AVISO --> VOCE(("você"))
    VOCE -- "aprovar · reabrir" --> FILA
```

O [núcleo](aboio/) usa apenas a biblioteca padrão. Os [oito papéis](agentes/) compartilham [regras comuns](agentes/_base.md). Ferramentas citadas nos fluxos, como Publora e LazaScope, precisam estar disponíveis no ambiente do executor. Rode `python -m unittest discover -s tests` para verificar a instalação.

### Estrutura

```text
aboio/       CLI · modal.py (dedução) · inducao.py (indução) · raciocinio.py (métodos e fontes) · fila.py (vigia) · aviso.py
agentes/     _base.md + 8 papéis · local/ (suas skills e regras, fora do git)
fluxos/      4 fluxos reais + exemplos/com-brechas.toml
skills/      skill "aboio" para Claude Code, Codex e Antigravity
docs/        pensamento.md · raciocinio.md · curral.md · logica-modal.md · integracoes.md
benchmarks/  contexto.py (tamanho dos prompts)
assets/      banner, diagramas (en/ em inglês) e ícones
tests/       45 testes  (python -m unittest discover -s tests)
```

**Documentação** · [Raciocínio adaptativo](docs/raciocinio.md) · [Crenças e inferências](docs/pensamento.md) · [Regras modais](docs/logica-modal.md) · [Protocolo de revisão](docs/curral.md) · [Integrações](docs/integracoes.md) · [Skill do Aboio](skills/aboio/SKILL.md)

### Créditos e inspiração

[last30days-skill](https://github.com/mvanhorn/last30days-skill) · [jev-social](https://github.com/socai-io/jev-social) · [instagram-skills](https://github.com/sergebulaev/instagram-skills) · [instagram-scraper](https://github.com/drawrowfly/instagram-scraper) · [Impeccable](https://github.com/pbakaus/impeccable) · [sleepy-agent](https://github.com/Shadow-Alex/sleepy-agent) · [ponytail](https://github.com/DietrichGebert/ponytail) · [LazaScope](https://github.com/kimineechan/LazaScope) · [herdr-jev](https://github.com/flaviomartil/herdr-jev).

Ícones das badges por [LobeHub](https://github.com/lobehub/lobe-icons), sob [licença MIT](assets/badges/LICENSE). As marcas pertencem aos respectivos titulares.

### Licença

[MIT](LICENSE) © 2026 Giovanne Martil.
