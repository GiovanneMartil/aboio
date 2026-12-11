<p align="center">
  <a href="README.md">Português (Brasil)</a> &nbsp;·&nbsp; <strong>English</strong>
</p>

<p align="center">
  <img src="assets/en/banner.svg" width="100%" alt="Aboio — AI agent orchestration with modal logic">
</p>

<p align="center">
  <strong>Which path lets an agent publish without review?</strong><br>
  Aboio finds the shortcut before the first model call. During a run, it tracks assumptions, checks risks and pauses for human decisions.
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&amp;logoColor=white">
  <img alt="Standard library only" src="https://img.shields.io/badge/dependencies-zero-287b66">
  <img alt="44 tests" src="https://img.shields.io/badge/tests-44-287b66">
  <img alt="13 methods" src="https://img.shields.io/badge/methods-13-b86122">
  <img alt="Alpha" src="https://img.shields.io/badge/status-alpha-9b453c">
</p>

<p align="center">
  <a href="#compatibility"><img src="assets/badges/claude.svg" alt="Claude Code"></a>
  <a href="#compatibility"><img src="assets/badges/openai.svg" alt="ChatGPT / Codex"></a>
  <a href="#compatibility"><img src="assets/badges/kimi.svg" alt="KIMI"></a>
  <a href="#compatibility"><img src="assets/badges/antigravity.svg" alt="Antigravity"></a>
  <a href="#compatibility"><img src="assets/badges/opencode.svg" alt="OpenCode"></a>
  <a href="#compatibility"><img src="assets/badges/deepseek.svg" alt="DeepSeek"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> · <a href="#compatibility">Compatibility</a> · <a href="#adaptive-reasoning">Reasoning</a> · <a href="#modal-audit">Audit</a> · <a href="#operations">Operations</a> · <a href="#reference">Reference</a>
</p>

**Aboio** is a Python CLI for coordinating AI agents across content and business workflows. Define the workflow in TOML, declare what each step needs and produces, and choose a program to run the prompts. A disk-backed queue lets a scheduler resume work later.

> In Brazil’s northeastern backcountry, *aboio* is the song a cattle herder uses to guide the herd. Here the workflow guides the agents.

## Quick start

From the repository root, use **Python 3.11+** to inspect a workflow without an account, model or API key. The CLI, TOML keys, bundled prompts and output markers use Portuguese. Keep the identifiers below as written.

```sh
python -m aboio auditar fluxos/revisao-semanal-gestao.toml
python -m aboio plano fluxos/revisao-semanal-gestao.toml
python -m aboio grafo fluxos/revisao-semanal-gestao.toml
```

With an empty history, the audit reports **zero findings**. The second command lists methods and candidate inputs. The third prints a Mermaid graph.

| Step | Additional methods | Candidate inputs |
|---|---|---|
| `numeros` | Observation | None |
| `diagnostico` | Abduction and counterinduction | `numeros` |
| `cisnes` | Forensic and counterfactual analysis | `numeros`, `diagnostico` |
| `plano` | Backward planning and systems thinking | `diagnostico`, `cisnes` |
| `decidir` | Human decision | Weekly plan |

For a failing example, run `python -m aboio auditar fluxos/exemplos/com-brechas.toml`. With an empty history, this example deliberately returns **13 findings** and exit code `1`.

## Compatibility

Aboio starts a local process for each step. The options below follow the vendors’ CLI documentation. Repository tests use local processes and simulated responses. Check authentication and live execution with each provider in your own environment.

| Platform | Integration | How the prompt reaches the model |
|---|---|---|
| [Claude](https://code.claude.com/docs/en/cli-reference) | Claude Code | `claude -p --output-format text` over stdin |
| [ChatGPT / Codex](https://developers.openai.com/codex/noninteractive/) | Codex CLI with [ChatGPT sign-in](https://developers.openai.com/codex/auth/) or an API key | `codex exec -` over stdin. The ChatGPT website is not involved. |
| [KIMI](https://moonshotai.github.io/kimi-cli/en/customization/print-mode.html) | Kimi Code CLI | `kimi --quiet` over stdin, final message only |
| [Antigravity](https://antigravity.google/docs/cli/headless/) | Google Antigravity CLI | `agy -p` with an instruction to read the step’s file. Requires file access. |
| [OpenCode](https://opencode.ai/docs/cli/commands/) | OpenCode CLI | `opencode run` with the prompt attached via `--file` |
| [DeepSeek](https://api-docs.deepseek.com/quick_start/agent_integrations/opencode/) | OpenCode provider | Connect the provider with `/connect` and select a DeepSeek model in OpenCode. |

<details>
<summary><strong>Configure a runner in aboio.toml</strong></summary>

If you have no local configuration yet, copy [aboio.exemplo.toml](aboio.exemplo.toml) to `aboio.toml`. Install and authenticate the CLI you choose. Edit the existing `[runner]` section and leave **one** active `comando` entry.

```toml
[runner]
entrada = "stdin"
comando = ["claude", "-p", "--output-format", "text"]
# comando = ["codex", "exec", "-"]
# comando = ["kimi", "--quiet"]
```

For file input, use this block instead. Aboio replaces `{prompt_arquivo}` with the path to the Markdown file.

```toml
[runner]
entrada = "argumento"
comando = ["opencode", "run", "Follow the instructions in the attached file.", "--file", "{prompt_arquivo}"]
# comando = ["agy", "-p", "Read the file '{prompt_arquivo}' and follow its instructions. If unavailable, reply BLOQUEIO: arquivo indisponivel."]
```

The process must return the final UTF-8 text on `stdout`, write diagnostics to `stderr` and exit with code zero on success. If your CLI mixes logs or JSON with the answer, use a local adapter to extract the final response. Keep the Portuguese markers intact.

> [!WARNING]
> KIMI print mode, including `--quiet`, automatically approves tool calls. Restrict the runner’s permissions. Aboio gates control the declared workflow and do not sandbox external processes.

</details>

## Adaptive reasoning

**Values** affect two decisions. Dogmas rule out forbidden paths. Among admissible options, `prioridades` tells the agent what to favor. The weekly plan puts data reliability ahead of impact on the bottleneck and execution cost. The model receives this order as guidance. The audit checks the declared dogmas.

The [local router](aboio/raciocinio.py) selects **up to two additional methods** from each step’s role and contract. Routing requires no extra model call. Set `metodos = []` to skip extra methods. Human gates, command steps and external actions receive none.

| Question | Available TOML methods |
|---|---|
| What did I observe, and what did I infer about someone’s intent? | `observacional`, `comportamental` |
| What follows from the premises, what pattern recurs and what could explain it? | `deducao`, `inducao`, `abducao` |
| How might participants react, and which bottleneck could emerge next? | `estrategico`, `sistemico` |
| Which prerequisite is missing, where did the data come from and what would change the decision? | `reverso`, `forense`, `contrafactual` |
| Could a rival theory, a mechanism from another field or an inverted assumption suggest a new test? | `contrainducao`, `analogia`, `inversao` |

### One rival hypothesis at a time

Inspired by Paul Feyerabend’s methodological pluralism, counterinduction invites the agent to challenge even a successful explanation. The [weekly diagnosis](fluxos/revisao-semanal-gestao.toml) pairs it with abduction.

```text
IDEIA: too few leads | overloaded sales team | conversion drops as the queue grows | compare response times within one channel
```

This optional line fits a **claim, alternative, prediction and test** into 480 characters. The queue separates it from the deliverable and shows it in `status`. It stays out of the fact base, inductive history and subsequent prompts. Drafting steps can use at most one creative method. Verification and external actions cannot use one.

### Context and cost

With `adaptativo = true`, the queue collects immediate predecessors, producers of required facts, inputs needed by rules and sources of risks under review. Add essential outputs with `contexto_extra`. In the carousel workflow the designer receives the script, while the auditor receives all four production steps.

The combined limit for prior outputs defaults to **24,000 characters** and rises to **48,000** in the carousel. Missing required inputs or overflow pause the step before a model call. Legacy mode includes up to 12,000 characters from every completed output.

| Characters per synthetic output | Carousel | Weekly review |
|---:|---:|---:|
| 200 | −1.3% | +8.7% |
| 2,000 | −18.3% | −1.0% |
| 8,000 | −27.9% | −9.8% |

Run `python -m benchmarks.contexto` to reproduce the change in total prompt length relative to legacy mode. Extra instructions can increase input size on short tasks. The [benchmark](benchmarks/contexto.py) measures characters. Billed tokens, latency and output quality require live model tests.

## Modal audit

Consider two paths to publication. One passes through review and the shortcut skips it. Both reach the same human gate.

```mermaid
flowchart TD
    A["Research"] --> B["Draft"]
    B --> C["Content review"]
    A --> D["Shortcut"]
    C --> E["Human approval"]
    D --> E
    E --> F["Publish"]
```

Approval can hold on every path (**□**) while review holds on only some (**◇**). If `publicar` requires `peca_auditada`, R1 reports the gap. If a risk can reach publication unchecked, R9 reports the shortest exposed path.

The engine computes the intersection and union of predecessor facts until both stabilize. This checks the declared structure. Source accuracy and content quality still need review.

<details>
<summary><strong>Belief layers and inductive memory</strong></summary>

![Layers of belief](assets/en/beliefs.svg)

| Layer | Example | Treatment |
|---|---|---|
| Dogma | Publishing requires approval | A violation prevents startup even with `--forcar`. |
| Axiom | The audience uses Instagram | The step in `testado_por` can refute the premise. The queue pauses, removes the fact and lists affected steps. |
| Theorem | Every path includes a review | The engine derives this property from the graph. |
| Hypothesis | A dense carousel reaches a 2% save rate in 48 hours | The analyst compares the metric with the target. |
| Evidence | A dated report with provenance | The agent must cite the source. |
| Assumption | An unsourced claim | The agent must flag the gap. |

The [memory module](aboio/inducao.py) logs verdicts in `estado/memoria.jsonl`. It estimates confidence using Laplace smoothing and a 60-day half-life. Test priority equals the number of affected steps times `1 − confidence`. A good track record never automatically turns a premise into a dogma.

</details>

<details>
<summary><strong>Audit rules and diagrams</strong></summary>

| Rule | What it detects |
|---|---|
| R0 | Unreachable step |
| R1 / R2 | Requirement missing on some paths or impossible on all paths |
| R3 | A terminal path can miss a goal |
| R5 | No step checks a declared risk |
| R6 | An external action lacks guaranteed approval or can run unattended |
| R7 | Declared rule or dogma violation |
| R8 | Loop with no reachable exit |
| R9 | A path reaches an external action with an unchecked risk |
| R10 | An output fact is never used |
| R11 | An axiom has no reachable test |
| R12 / R13 | Fragile or established premises and recurring risks |

High-severity findings block normal startup. Dogmas in R6, R7 and R8 still apply with `--forcar`. R9 counts a check declared on the action step itself. For irreversible actions, verify **before** executing the action.

![Possible worlds and publishing paths](assets/en/kripke.svg)

![Intersection and union of facts](assets/en/truth-table.svg)

![Fixed-point analysis of a loop](assets/en/fixed-point.svg)

![Obligations, prohibitions and permissions](assets/en/deontic-square.svg)

![Impact of a refuted premise](assets/en/impact.svg)

</details>

## Operations

### Included workflows

| Workflow | Outcome | Mode |
|---|---|---|
| [Weekly carousel](fluxos/carrossel-semanal.toml) | Research, brief, copy, design, review, approval, publishing and metrics after 48 hours | Adaptive |
| [Management review](fluxos/revisao-semanal-gestao.toml) | Diagnosis, risk review and up to three priorities for human approval | Adaptive |
| [Trend radar](fluxos/radar-tendencias.toml) | Reviewed opportunities for you to choose from | Legacy context |
| [Machine check](fluxos/maquina-vigiada.toml) | Compares Windows with a local [LazaScope](https://github.com/kimineechan/LazaScope) baseline and reviews changes | Command and reviewer |

### Dry run without a model

From the project root, use the sample configuration with its empty runner. This PowerShell example resumes only the run it just created.

```powershell
python -m aboio --config aboio.exemplo.toml auditar fluxos/radar-tendencias.toml
$id = python -m aboio --config aboio.exemplo.toml iniciar fluxos/radar-tendencias.toml --tema "Leilões de imóveis"
python -m aboio --config aboio.exemplo.toml retomar --execucao $id --off
python -m aboio --config aboio.exemplo.toml status
```

Inspect the prompts in `estado/<id>/prompts/`. A dry run writes placeholder outputs and advances the queue. Start a **new run** when switching to a live model. A step’s own `comando` still executes even when the global runner is empty.

### Run and resume

For live runs, use your local configuration and check tool permissions. Replace `ID` with a live run identifier.

| Command | Purpose |
|---|---|
| `python -m aboio iniciar fluxos/radar-tendencias.toml --tema "IA"` | Audit, create a run and return its ID. |
| `python -m aboio retomar --execucao ID --off` | Run only steps allowed while you are away. |
| `python -m aboio status` | Show pending decisions and creative hypotheses. |
| `python -m aboio aprovar ID decidir --nota "Option 2"` | Record a decision after review. Only a ready human gate can be approved. |
| `python -m aboio reabrir ID curral` | Reopen the review after fixing the cause of a block. |
| `python -m aboio retomar --execucao ID` | Resume with the operator present. Eligible external actions may run. |
| `python -m aboio inducao` | Summarize prior verdicts. |
| `python -m aboio agendar --cada 30` | Print a Windows Task Scheduler command. |

Each run keeps `estado.json`, `prompts/` and `saidas/`. A scheduler can call `retomar --off` without keeping a model active between runs. Here `offline = true` means unattended execution. A step may still need network access. [Notifications](aboio/aviso.py) support Windows, ntfy, Telegram and webhooks.

**When the queue stops.** `BLOQUEIO:` (blocked), `RISCO nome: FALHA` (risk check failed) and `AXIOMA A1: REFUTADO` (axiom refuted) pause progress. In adaptive mode with a live runner, missing required verdicts also block the run. If the designated tester refutes an axiom, revise the premise and start a new run.

## Reference

<details>
<summary><strong>Minimal adaptive workflow</strong></summary>

Save as `fluxos/meu-fluxo.toml` and run `python -m aboio auditar fluxos/meu-fluxo.toml`.

```toml
[fluxo]
nome = "meu-fluxo"
inicio = "pesquisa"
objetivo = ["pauta_revisada"]
adaptativo = true
limite_contexto = 24000
prioridades = ["source accuracy", "usefulness"]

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
descricao = "Check the sample and cite the sources."
requer = ["amostra_representativa"]
produz = ["fonte_citada"]
riscos = ["vies_de_amostra"]
offline = true
proximos = ["pauta"]

[[passo]]
id = "pauta"
agente = "estrategista"
descricao = "Suggest a brief and a test."
metodos = ["abducao", "analogia"]
requer = ["fonte_citada"]
produz = ["pauta"]
offline = true
proximos = ["curral"]

[[passo]]
id = "curral"
agente = "auditor"
descricao = "Review the brief and check how the sample was collected."
requer = ["pauta", "fonte_citada"]
verifica = ["vies_de_amostra"]
produz = ["pauta_revisada"]
offline = true
```

</details>

### Architecture

```mermaid
flowchart TD
    T["TOML"] --> M["modal.py · audit"]
    M -->|Allowed| Q["fila.py · persistent queue"]
    Q --> R["raciocinio.py · methods and inputs"]
    R --> X["Local runner"]
    X --> V{"Verdict"}
    V -->|Continue| Q
    V -->|Pause| N["aviso.py · operator"]
    V --> I["inducao.py · memory"]
    I -->|History| A["Audit report"]
    M --> A
```

The [core](aboio/) uses only the Python standard library. The [eight roles](agentes/) share [common instructions](agentes/_base.md). Tools named in workflows, such as Publora and LazaScope, must be available in the runner environment. Run `python -m unittest discover -s tests` to check your installation.

**Further reading in Portuguese** · [Adaptive reasoning](docs/raciocinio.md) · [Beliefs and inference](docs/pensamento.md) · [Modal rules](docs/logica-modal.md) · [Review protocol](docs/curral.md) · [Integrations](docs/integracoes.md) · [Aboio skill](skills/aboio/SKILL.md)

### Credits and inspiration

[last30days-skill](https://github.com/mvanhorn/last30days-skill) · [jev-social](https://github.com/socai-io/jev-social) · [instagram-skills](https://github.com/sergebulaev/instagram-skills) · [instagram-scraper](https://github.com/drawrowfly/instagram-scraper) · [Impeccable](https://github.com/pbakaus/impeccable) · [sleepy-agent](https://github.com/Shadow-Alex/sleepy-agent) · [ponytail](https://github.com/DietrichGebert/ponytail) · [LazaScope](https://github.com/kimineechan/LazaScope) · [herdr-jev](https://github.com/flaviomartil/herdr-jev).

Badge icons by [LobeHub](https://github.com/lobehub/lobe-icons) under the [MIT license](assets/badges/LICENSE). Trademarks belong to their respective owners.
