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
  <img alt="45 tests" src="https://img.shields.io/badge/tests-45-287b66">
  <img alt="13 methods" src="https://img.shields.io/badge/methods-13-b86122">
  <img alt="Modal logic" src="https://img.shields.io/badge/logic-%E2%96%A1%20%E2%97%87%20O%20K-b86122">
  <img alt="Audit R0–R13" src="https://img.shields.io/badge/audit-R0%E2%80%93R13-b86122">
  <img alt="MIT license" src="https://img.shields.io/badge/license-MIT-287b66">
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
  <a href="#why-it-exists">Why</a> · <a href="#quick-start">Quick start</a> · <a href="#compatibility">Compatibility</a> · <a href="#how-aboio-thinks">How it thinks</a> · <a href="#adaptive-reasoning">Reasoning</a> · <a href="#modal-audit">Audit</a> · <a href="#the-logic-in-diagrams">Diagrams</a> · <a href="#the-watcher-working-while-youre-away">Watcher</a> · <a href="#guarantees">Guarantees</a> · <a href="#reference">Reference</a>
</p>

**Aboio** is a Python CLI for coordinating AI agents across content and business workflows. Define the workflow in TOML, declare what each step needs and produces, and choose a program to run the prompts. A disk-backed queue lets a scheduler resume work later.

> In Brazil’s northeastern backcountry, *aboio* is the song a cattle herder uses to guide the herd. Here the workflow guides the agents.

## Why it exists

Content and business operations run by agents tend to fail in three ways, and none of them is the model writing badly:

1. **The gap on the crooked path.** The happy path has a review, but a shortcut (rework, a rush, a forgotten branch) reaches publication without it.
2. **The invisible premise.** "Our audience is on Instagram", "this week's numbers are right". Nobody wrote it down, nobody tested it, and the whole plan rests on it.
3. **The agent left alone.** You step away, the agent keeps going, and it either stops without telling you or does what it shouldn't: publishes, loops all night, or runs on a machine that changed without anyone noticing.

Aboio tackles all three: it **proves** the workflow before running it, **declares** every belief with the right weight and **watches** the run, notifying you when it needs you.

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

## How Aboio thinks

<p align="center">
  <img src="assets/en/beliefs.svg" width="88%" alt="Layers of belief: dogma, axiom, theorem, hypothesis, evidence and assumption">
</p>

Every workflow carries beliefs. Aboio makes you say **what kind** each one is, because each kind changes in its own way and fails in its own way:

| Layer | Example | Who changes it | If it fails |
|---|---|---|---|
| **Dogma** | Nothing goes public without your approval | Only you, by editing the TOML | The workflow does not start. Not even `--forcar` (force) gets through. |
| **Axiom** | The audience that buys is on Instagram | Evidence: the `testado_por` step | The queue stops, the fact is removed and the notification shows the **impact radius** |
| **Theorem** | `peca_auditada` holds on every path to `publicar` | Nobody: the engine derives it | Becomes a gap (R1) or an impossible step (R2) |
| **Hypothesis** | A dense carousel reaches ≥ 2% saves in 48 h | The number | Triggers the kill switch; the retro proposes a workflow change |
| **Evidence (K)** | A report with source and period | It is a record | Without a source, it is downgraded to an assumption |
| **Assumption** | A claim without a source | Nobody assumes it unmarked | The agent flags `[suposição]` and the review hunts unmarked ones |

**Dogma or axiom?** The test is the cost of being wrong, not confidence. If a mistake is irreversible, expensive or breaks an external rule (professional bodies, advertising, data protection, platform terms), it is a dogma. If it is reversible and cheap to detect, it is an axiom: assume it to move fast, but name who tests it. An untested axiom is a dogma by laziness, and the engine flags it (R11).

### Each agent's cycle

Each agent gets a prompt built from the common rules, its role, the beliefs in force, earlier outputs and the step contract, and always follows the same cycle:

```mermaid
flowchart LR
    A["beliefs +<br/>guaranteed facts"] --> B["maps variables<br/>□ ◇ O P K ¬K"]
    B --> C{"breaks a<br/>dogma?"}
    C -- yes --> X["BLOQUEIO (blocked)"]
    C -- no --> D["smallest complete<br/>delivery"]
    D --> E["tests axioms<br/>MANTIDO / REFUTADO"]
    E --> F["checks risks<br/>OK / FALHA"]
    F --> G["facts delivered"]
```

Mapping comes **before** production on purpose: whoever starts by writing defends what they wrote, and whoever starts by listing premises can still change their mind.

| Variable | Question the agent answers before producing |
|---|---|
| **□ necessary** | What must be true for this step to succeed? |
| **◇ possible failure** | What could go wrong, however unlikely? |
| **O obligatory** | Which external rule applies? |
| **P permitted** | What can I do alone, without approval? |
| **K evidence** | What do I know with a source, and what is an `[suposição]` (assumption)? |
| **¬K blind spot** | What is nobody in the workflow looking at? |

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

### The logical paths

The engine and the agents use a few forms of inference, each in its own place. The long version, with the full trace of a carousel, is in [docs/pensamento.md](docs/pensamento.md) (Portuguese).

**Modus ponens: moving forward.** A step runs only when every proposition it `requer` (requires) is in the fact base. Nothing runs "because it looks ready".

**□ and ◇: finding the gap.** In the diagram above, at `publicar` ◇peca_auditada holds (through the review branch) but □peca_auditada does not (the shortcut skips it). So ◇¬peca_auditada: **there is a future where something is published without review.** Since □ is intersection and ◇ is union over a fixed point, loops close too.

**Deontic: what is obligatory.** O(aprovado_humano) before every external effect, F(external ∧ offline). The check uses □: what is obligatory must hold on every path, not only the happy one.

**Epistemic: who knows.** ◇r ∧ ¬K(r) is a **blind spot**: the risk can happen and no step checks it. K(r) only after publishing is a **late check**: not a review, an autopsy.

**Chained modus tollens: stepping back.** If an axiom falls, everything that depended on it loses its footing. The engine computes the **impact radius** before running (so you see which premises carry the most weight) and during the run (to say exactly what stopped):

```text
AXIOMA A1: REFUTADO audience moved to TikTok
→ BLOQUEIO: axioma refutado (A1); caem: curral, design, estrategia, metricas, pesquisa, portao, publicar, roteiro
```

**Abduction and reductio ad absurdum: the review pen.** The auditor assumes the piece was published **and went wrong**, looks for the shortest path to that outcome and proposes the hidden variable nobody put in the workflow. Protocol in [docs/curral.md](docs/curral.md) (Portuguese).

### The logic in diagrams

<table>
<tr>
<td width="50%"><img src="assets/en/kripke.svg" alt="The workflow as a Kripke model"><br><sub><b>Kripke.</b> A step becomes one world per path; □ asks "on all?", ◇ "on some?".</sub></td>
<td width="50%"><img src="assets/en/truth-table.svg" alt="Truth table for necessary and possible"><br><sub><b>Truth table.</b> □ is ∧ over predecessors, ◇ is ∨: guaranteed, gap or impossible.</sub></td>
</tr>
<tr>
<td width="50%"><img src="assets/en/fixed-point.svg" alt="Fixed point in a workflow with a loop"><br><sub><b>Fixed point.</b> How the engine closes loops: □ shrinks, ◇ grows, until nothing changes.</sub></td>
<td width="50%"><img src="assets/en/deontic-square.svg" alt="Deontic square"><br><sub><b>Deontic square.</b> Obligatory, forbidden, permitted and optional, and where each one lives.</sub></td>
</tr>
<tr>
<td colspan="2"><img src="assets/en/impact.svg" alt="Impact radius by modus tollens"><br><sub><b>Impact radius.</b> A refuted axiom brings down everything that depended on it, and shows which premise to test first.</sub></td>
</tr>
</table>

### Deduction, induction and abduction

| Method | In Aboio | Formalized? |
|---|---|---|
| **Deduction** | modus ponens, □/◇ over a fixed point, deontic logic, modus tollens, reductio ad absurdum | ✅ in code |
| **Abduction** | the auditor's hidden variable and pre-mortem; `abducao` in the method router | 🟡 in the agent's method |
| **Induction** | memory of every axiom and risk test; Laplace confidence with decay; R12, R13 and test priority | ✅ in code |

The [memory](aboio/inducao.py) closes the loop: on every run, each `AXIOMA …: MANTIDO/REFUTADO` (held/refuted) and `RISCO …: OK/FALHA` becomes a case in `estado/memoria.jsonl`. Confidence uses Laplace smoothing with a 60-day half-life. The audit then says which premise is fragile, which risk became a pattern and **which axiom to test first** (impact radius × `1 − confidence`):

```text
| Axiom | Cases | Held / refuted | Confidence | Radius | Priority | Verdict      |
| A2    | 4     | 1 / 3          | 0.32       | 7      | 4.8      | fragile      |
| A1    | 6     | 6 / 0          | 0.85       | 8      | 1.2      | consolidated |
```

Induction never promotes anything to a dogma on its own: a dogma depends on the cost of being wrong, not on how often it was right.

### Audit rules

| Rule | Formula | Catches | Dogma? |
|---|---|---|---|
| R0 unreachable | ¬◇reaches(s) | a step no path reaches | |
| R1 gap | ◇¬p at s | a branch arrives without the requirement | |
| R2 impossible | ¬◇p at s | a requirement nobody produces | |
| R3 goal | ¬□(end → g) | the workflow can end without its goal | |
| R5 blind spot | ◇r ∧ ¬K(r) | a risk nobody checks | |
| R6 deontic | O(aprovado_humano) | external effect without your approval | ✅ |
| R6 offline | □(offline → ¬external) | an agent publishing alone | ✅ |
| R7 dogma / rule | □(if → before) | a declared belief broken | ✅ / — |
| R8 loop | □◇loop ∧ ¬◇end | a loop with no exit | ✅ |
| R9 late | ◇(external ∧ ¬K(r)) | a branch reaching the effect without checking the risk | |
| R10 waste | p ∧ ¬◇use(p) | output nobody uses | |
| R11 axiom | □a ∧ ¬◇test(a) | a premise without a test | |
| R12 induction | P(a) from memory | fragile or consolidated axiom | |
| R13 recurring | P(r) from memory | a risk that became a pattern | |

High findings block a normal start. The dogmas in R6, R7 and R8 still apply with `--forcar`. A check declared in the step itself counts for R9. To avoid an irreversible effect, run the check **before** it. Full table in [docs/logica-modal.md](docs/logica-modal.md) (Portuguese).

## Operations

### Included workflows

| Workflow | Outcome | Mode |
|---|---|---|
| [Weekly carousel](fluxos/carrossel-semanal.toml) | Research, brief, copy, design, review, approval, publishing and metrics after 48 hours | Adaptive |
| [Management review](fluxos/revisao-semanal-gestao.toml) | Diagnosis, risk review and up to three priorities for human approval | Adaptive |
| [Trend radar](fluxos/radar-tendencias.toml) | Reviewed opportunities for you to choose from | Legacy context |
| [Machine check](fluxos/maquina-vigiada.toml) | Compares Windows with a local [LazaScope](https://github.com/kimineechan/LazaScope) baseline and reviews changes | Command and reviewer |

| Workflow | Dogma | Tested axioms |
|---|---|---|
| Weekly carousel | D1: nothing published without approval, a source and a reviewed piece | A1 audience on Instagram · A2 dense content earns saves |
| Management review | D1: no plan without mapped risks | A1 the numbers are reliable |
| Trend radar | built-in only | A1 30 days are enough |
| Watched machine | D1: no snapshot, no release | A1 the baseline snapshot is reliable |

To watch the audit catch failures, run the [example with gaps](fluxos/exemplos/com-brechas.toml).

### Agents

| Agent | Does | Public tools |
|---|---|---|
| [researcher](agentes/pesquisador.md) | What is happening, with sources | last30days, jev-social, instagram-skills, instagram-scraper, sharp-search |
| [strategist](agentes/estrategista.md) | Thesis, hypothesis, kill switch, plan | router methods + your skills |
| [writer](agentes/roteirista.md) | The piece in the brand's voice | `ig-*` from instagram-skills |
| [designer](agentes/designer.md) | Art that doesn't look AI-made | Impeccable |
| [auditor](agentes/auditor.md) | The review pen: gaps, blind spots, pre-mortem | [review protocol](docs/curral.md) |
| [publisher](agentes/publicador.md) | Exactly what was approved, nothing more | Publora |
| [analyst](agentes/analista.md) | Metric, verdict, retro in TOML | Publora, ig-audience-insights |
| [tool](agentes/ferramenta.md) | Deterministic step, no model | the step's `comando` (e.g. lazascope-cli) |

Your private skills and brand rules live in `agentes/local/<role>.md`, outside git. The queue appends that file to the public role in the prompt ([how it works](agentes/LOCAL.md), Portuguese).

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

### The watcher: working while you're away

```mermaid
sequenceDiagram
    autonumber
    participant T as Scheduler (30 min)
    participant F as Queue
    participant A as Agent
    participant V as You
    T->>F: retomar --off
    F->>F: lock · ready offline steps
    F->>A: step prompt
    A-->>F: delivery + MANTIDO/REFUTADO + RISCO OK/FALHA
    alt all ok
        F->>F: store facts · continue
    else blocked, axiom refuted or human gate
        F->>V: notification (toast · phone)
        V->>F: aboio aprovar / reabrir
    end
    Note over F,V: external effects never run while you're away (dogma)
```

- **No tokens burned while waiting.** Nothing stays awake: the scheduler wakes the queue, it runs what is ready and goes back to sleep. The idea comes from [sleepy-agent](https://github.com/Shadow-Alex/sleepy-agent), brought to Windows and to any CLI.
- **Scheduled waits.** `apos_h = 48` makes the analyst read the metrics two days after publishing, without anyone remembering.
- **[ponytail](https://github.com/DietrichGebert/ponytail) discipline.** Every agent delivers the smallest complete thing: no extras, no rewriting a colleague's work.
- **Watched machine.** Before leaving agents alone, the `maquina-vigiada` workflow uses [LazaScope](https://github.com/kimineechan/LazaScope), read-only, to compare the machine with a baseline: what started launching itself, what connects out and which protection went down.

### A step's life cycle

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> running: requires ⊆ facts
    pending --> waiting_for_human: agent = human, or you're away and step isn't offline
    running --> done: output ok
    running --> waiting_for_human: BLOQUEIO · RISCO FALHA · AXIOMA REFUTADO
    running --> pending: technical failure (retry)
    running --> failed: retries exhausted
    waiting_for_human --> done: aboio aprovar
    waiting_for_human --> pending: aboio reabrir
    pending --> skipped: no path arrived
    done --> [*]
```

## Guarantees

- **Nothing external while you're away.** Built-in dogma: the workflow won't start if its design allows it, and the queue stops at the gate.
- **Every premise has an owner.** An untested axiom shows up in the report (R11), and a refuted axiom stops the queue with its impact radius.
- **Learns across runs.** Inductive memory flags fragile premises (R12) and recurring risks (R13) and ranks tests by priority.
- **Every block notifies.** `BLOQUEIO:`, `RISCO ...: FALHA` and `AXIOMA ...: REFUTADO` stop the step and send a notification.
- **One watcher at a time.** A lock on disk, retries with backoff and a recorded give-up.
- **Readable state.** `estado/<run>/estado.json`, `prompts/` and `saidas/`, with a history of every event.
- **Standard library only.** Python 3.11+, no `pip install`.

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

The three phases in detail:

```mermaid
flowchart TB
    subgraph prova["1 · Proof (before running)"]
        TOML["fluxos/*.toml<br/>steps · dogmas · axioms"] --> MOTOR["modal.py · deduction<br/>□ ◇ by fixed point · R0–R11"]
        MEM["inducao.py · induction<br/>memoria.jsonl · R12–R13"] --> REL
        MOTOR --> REL["report<br/>gaps · impact radius · test priority"]
    end
    subgraph execucao["2 · Execution (disk-backed queue)"]
        FILA["fila.py<br/>estado.json per run"] --> PROMPT["raciocinio.py + prompt<br/>_base + role + local + beliefs + sources"]
        PROMPT --> RUNNER["local runner<br/>Claude · Codex · Kimi · Antigravity · OpenCode"]
        RUNNER --> FILA
    end
    subgraph vigia["3 · Watcher (you're away)"]
        AGENDA["Task Scheduler<br/>retomar --off"] --> FILA
        FILA --> AVISO["aviso.py<br/>toast · ntfy · Telegram · webhook"]
    end
    MOTOR -- "refuses if a dogma breaks" --> FILA
    FILA -- "MANTIDO/REFUTADO · OK/FALHA" --> MEM
    AVISO --> VOCE(("you"))
    VOCE -- "aprovar · reabrir" --> FILA
```

The [core](aboio/) uses only the Python standard library. The [eight roles](agentes/) share [common instructions](agentes/_base.md). Tools named in workflows, such as Publora and LazaScope, must be available in the runner environment. Run `python -m unittest discover -s tests` to check your installation.

### Layout

```text
aboio/       CLI · modal.py (deduction) · inducao.py (induction) · raciocinio.py (methods and sources) · fila.py (watcher) · aviso.py
agentes/     _base.md + 8 roles · local/ (your skills and rules, outside git)
fluxos/      4 real workflows + exemplos/com-brechas.toml
skills/      "aboio" skill for Claude Code, Codex and Antigravity
docs/        pensamento.md · raciocinio.md · curral.md · logica-modal.md · integracoes.md
benchmarks/  contexto.py (prompt size)
assets/      banner, diagrams (en/ in English) and icons
tests/       45 tests  (python -m unittest discover -s tests)
```

**Further reading in Portuguese** · [Adaptive reasoning](docs/raciocinio.md) · [Beliefs and inference](docs/pensamento.md) · [Modal rules](docs/logica-modal.md) · [Review protocol](docs/curral.md) · [Integrations](docs/integracoes.md) · [Aboio skill](skills/aboio/SKILL.md)

### Credits and inspiration

[last30days-skill](https://github.com/mvanhorn/last30days-skill) · [jev-social](https://github.com/socai-io/jev-social) · [instagram-skills](https://github.com/sergebulaev/instagram-skills) · [instagram-scraper](https://github.com/drawrowfly/instagram-scraper) · [Impeccable](https://github.com/pbakaus/impeccable) · [sleepy-agent](https://github.com/Shadow-Alex/sleepy-agent) · [ponytail](https://github.com/DietrichGebert/ponytail) · [LazaScope](https://github.com/kimineechan/LazaScope) · [herdr-jev](https://github.com/flaviomartil/herdr-jev).

Badge icons by [LobeHub](https://github.com/lobehub/lobe-icons) under the [MIT license](assets/badges/LICENSE). Trademarks belong to their respective owners.

### License

[MIT](LICENSE) © 2026 Giovanne Martil.
