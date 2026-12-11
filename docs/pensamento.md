# Como o aboio pensa

> Um fluxo de trabalho é um sistema de variáveis. O trabalho do aboio é **reduzir a incerteza antes de gastar token ou reputação**, e mostrar onde ela continua.

Este documento explica o raciocínio por inteiro: que tipos de crença existem, quem pode mudar cada uma, quais inferências o motor e os agentes usam, e o que acontece quando uma premissa cai.

---

## 1. A hierarquia de crenças

Todo fluxo carrega crenças. O erro mais comum em operação de conteúdo e gestão não é a crença errada. É **não saber que tipo de crença ela é**: uma suposição tratada como dogma, ou uma regra inegociável tratada como "depende".

O aboio obriga a declarar cada crença numa camada:

| Camada | O que é | Quem cria | Quem pode mudar | Como é checada | Se falhar |
|---|---|---|---|---|---|
| **Dogma** | Invariante inegociável. Errar custa algo irreversível: reputação, sanção do conselho profissional, dinheiro, dado pessoal. | Você, no TOML (`[[dogma]]`), mais os embutidos | **Só você**, editando o arquivo. Agente nenhum relaxa. | Auditoria estrutural (R6, R7-dogma, R8) | O fluxo **não inicia**. Nem `--forcar` passa. |
| **Axioma** | Premissa aceita sem prova para poder andar, com teste marcado. | Você ou o estrategista (`[[axioma]]`) | A evidência. O passo `testado_por` pode refutá-la. | O agente responde `AXIOMA A1: MANTIDO` ou `REFUTADO` | A fila **para**, o fato sai da base, e o aviso diz o **raio de queda**. |
| **Teorema** | O que é consequência lógica do fluxo: □p e ◇p em cada passo. | O motor (`aboio auditar`) | Ninguém: é derivado | Ponto fixo sobre o grafo | É reportado como brecha (R1), passo impossível (R2) e afins. |
| **Hipótese** | Aposta testável do estrategista: se X, a métrica Y muda Z em N dias. | Estrategista | O analista, com o número | Retro do analista | Kill-switch: para a frente de trabalho. |
| **Evidência (K)** | Fato com fonte, link e data. | Pesquisador, analista | Ninguém: é registro | Auditor confere a fonte | Rebaixada para suposição. |
| **Suposição** | Afirmação sem fonte, marcada `[suposição]`. | Qualquer agente | Qualquer agente | O auditor caça as que não foram marcadas | Vira achado do curral. |

### Por que separar axioma de dogma

A diferença é o **custo do erro**, não a confiança na crença.

- **Dogma:** o erro é irreversível ou caro demais para descobrir na prática. "Nada vai a público sem o seu ok" é dogma porque um post errado não volta atrás, mesmo que você tenha 99% de confiança no roteirista.
- **Axioma:** o erro é reversível e barato de detectar. "O público está no Instagram" é axioma: assumir isso acelera, e se for falso, a pesquisa mostra e o fluxo para antes de produzir.

Duas falhas simétricas, que o motor acusa:

- **Axioma sem teste (R11).** Se nenhum passo testa a premissa, ela vira dogma por preguiça, sem ninguém ter decidido. O fluxo continua, mas o relatório mostra.
- **Dogma em excesso.** Tudo inegociável paralisa. Critério para promover uma crença a dogma: ela precisa passar em **(a)** o erro é irreversível, **(b)** custa mais que a semana de trabalho, ou **(c)** há regra externa (conselho profissional, publicidade, LGPD, termos da plataforma).

### Dogmas embutidos

Valem para todo fluxo e não se desligam:

| Dogma | Fórmula | Por quê |
|---|---|---|
| Aprovação antes do externo | O(aprovado_humano) antes de `efeito = "externo"` | Publicar, enviar e pagar não voltam atrás |
| Agente sozinho não age fora | □(offline → ¬externo) | Você não está lá para ver o erro |
| Sem laço eterno | ¬(□◇laço ∧ ¬◇fim) | Agente off preso em laço queima token a noite toda |

---

## 2. O ciclo de raciocínio de cada agente

Cada passo é executado por um agente que recebe um prompt montado pelo aboio, com regras comuns, papel, crenças em vigor, saídas anteriores e contrato de entrega, e segue o mesmo ciclo:

```mermaid
flowchart TD
    A["Recebe: dogmas, axiomas,<br/>fatos garantidos, saídas anteriores"] --> B["Mapeia variáveis<br/>□ necessário · ◇ possível falha · O obrigatório<br/>P permitido · K evidência · ¬K ponto cego"]
    B --> C{"Algum dogma<br/>seria violado?"}
    C -- sim --> X["BLOQUEIO: motivo<br/>(fila para e avisa)"]
    C -- não --> D["Produz a entrega mínima completa<br/>(disciplina ponytail)"]
    D --> E{"Tem axioma<br/>para testar?"}
    E -- sim --> F["AXIOMA A1: MANTIDO<br/>ou REFUTADO + evidência"]
    E -- não --> G
    F --> G{"Tem risco<br/>para verificar?"}
    G -- sim --> H["RISCO r: OK<br/>ou FALHA → BLOQUEIO"]
    G -- não --> I["Fatos entregues"]
    H --> I
```

O mapeamento de variáveis vem **antes** da produção de propósito: o agente que começa escrevendo defende o que escreveu, e o que começa listando premissas ainda consegue mudar de ideia.

---

## 3. Os caminhos lógicos

O aboio usa poucas formas de inferência, cada uma num lugar.

### 3.1 Modus ponens: andar

```
requer(s) ⊆ fatos     s pronto
─────────────────────────────────
           s executa
```

A fila só roda um passo quando cada proposição que ele `requer` está na base de fatos, que guarda axiomas mais o que os passos já produziram. Avançar é dedução: nada roda "porque parece pronto".

### 3.2 Necessidade e possibilidade: achar a brecha

Num fluxo com ramos há vários futuros. A lógica comum pergunta "p é verdade?". A modal pergunta **em quais futuros**.

```mermaid
flowchart LR
    pesquisa -->|ramo 1| roteiro --> curral["curral<br/>produz: auditada"] --> publicar
    pesquisa -->|ramo 2: pressa| atalho --> publicar
```

Na entrada de `publicar`:

- Pelo ramo 1, `auditada` vale. Pelo ramo 2, não vale.
- **◇auditada** é verdadeiro: existe um caminho em que ela vale.
- **□auditada** é falso: não vale em todos os caminhos.
- Logo **◇¬auditada**: existe um futuro em que se publica sem auditoria. Essa é a **brecha (R1)**.

O caminho feliz está certo, mas um ramo (atalho, retrabalho, pressa de sexta-feira) chega ao mesmo lugar sem a garantia. A auditoria acha esse ramo antes de ele acontecer.

Formalmente, o fluxo é lido como um **modelo de Kripke** M = ⟨W, R, V⟩. Os mundos W são os pontos de cada caminho (o passo mais o que já aconteceu), R é "pode seguir para" e V(p) diz em que mundos p vale. Um único passo `publicar` vira dois mundos, um por caminho:

<p align="center"><img src="../assets/kripke.svg" width="100%" alt="O fluxo desdobrado em mundos possíveis: publicar aparece em um mundo com auditoria e outro sem"></p>

Num passo com vários antecessores, □ é a conjunção (∧) do que chega por cada um e ◇ é a disjunção (∨). A tabela-verdade mostra as quatro situações possíveis de uma proposição:

<p align="center"><img src="../assets/tabela-verdade.svg" width="100%" alt="Tabela-verdade: garantido quando vale por todos os antecessores, brecha quando só por alguns, impossível quando por nenhum"></p>

O cálculo é um ponto fixo: □ na entrada de um passo é a **interseção** do que sai de cada antecessor, e ◇ é a **união**. Em ciclos, □ só encolhe e ◇ só cresce, então o cálculo termina:

<p align="center"><img src="../assets/ponto-fixo.svg" width="100%" alt="Iterações do ponto fixo num fluxo com laço: necessário encolhe de x,y,z para x; possível cresce de vazio para x,y,z; na volta 3 nada muda"></p>

### 3.3 Lógica deôntica: o que é obrigatório e o que é proibido

| Operador | Leitura | Onde mora |
|---|---|---|
| O(p) | é obrigatório que p | `requer` de passos externos, dogmas |
| P(p) | é permitido que p | `efeito = "leitura"/"escrita"`, `offline = true` |
| F(p) | é proibido que p | F(externo ∧ offline), F(publicado ∧ ¬aprovado_humano) |

O(p) significa que p precisa valer em todo caminho até o efeito. Por isso a checagem deôntica usa □, não ◇.

Os quatro operadores se relacionam pelo quadrado deôntico: Op e Fp não podem valer juntos; Pp e P¬p não podem faltar juntos; e Op implica Pp. No aboio, F vira dogma, P é o que roda com você off, e P¬ garante que parar (`BLOQUEIO`) nunca é erro:

<p align="center"><img src="../assets/quadrado-deontico.svg" width="100%" alt="Quadrado deôntico com exemplos do aboio em cada canto"></p>

### 3.4 Lógica epistêmica: quem sabe o quê

- **K(r):** algum passo verifica o risco r (`verifica`). O risco é conhecido.
- **¬K(r) ∧ ◇r:** o risco pode acontecer e ninguém olha. É o **ponto cego (R5)**.
- **R9** procura um caminho até o efeito externo sem passar por quem verifica o risco. O relatório mostra o menor caminho descoberto.

### 3.5 Modus tollens em cadeia: recuar quando algo cai

```
A1 → pesquisa → estratégia → roteiro → ...      (cada um depende do anterior)
¬A1  (a pesquisa refutou A1)
────────────────────────────────────────────
nada depois de A1 tem base: o "raio de queda"
```

Quando um axioma é refutado, o aboio:

1. tira a proposição da base de fatos;
2. calcula o **raio de queda**: todo passo que `requer` a proposição e, em cadeia, todo passo que requer o que esses produziriam;
3. para a fila e avisa: `axioma refutado (A1); caem: curral, design, estrategia, metricas, pesquisa, portao, publicar, roteiro`.

O relatório de auditoria mostra o raio de queda de cada axioma **antes** de rodar. Assim você vê quais premissas sustentam mais peso e merecem teste mais cedo.

<p align="center"><img src="../assets/raio-de-queda.svg" width="100%" alt="Cascata de modus tollens: A1 refutado derruba pesquisa, estratégia, roteiro, design, curral, portão, publicar e métricas"></p>

### 3.6 Abdução: a variável escondida (auditor)

Dedução vai da regra ao caso. A abdução vai do efeito à melhor explicação: "o carrossel teve alcance alto e zero salvamento; que variável fora do fluxo explica isso?". O auditor e o analista são obrigados a propor uma variável escondida por entrega, como algoritmo, data, notícia ou concorrente.

### 3.7 Redução ao absurdo: o pré-mortem do curral

O auditor assume que a peça foi publicada **e deu errado**, e procura o caminho mais curto até esse desastre: print fora de contexto, denúncia ao conselho profissional, número sem fonte, dado pessoal num slide. Se acha um caminho plausível, ele vira achado. Se o caminho é inevitável, vira `BLOQUEIO`.

---

### 3.8 Dedução, indução e abdução: o que o aboio faz hoje

| Método | Direção | No aboio | Quem faz | Formalizado no código? |
|---|---|---|---|---|
| **Dedução** | da regra ao caso, com certeza | modus ponens (andar), □/◇ por ponto fixo, deôntica, modus tollens (raio de queda), redução ao absurdo | motor + fila | **sim**: `modal.py`, `fila.py` |
| **Abdução** | do efeito à melhor explicação | variável escondida, pré-mortem | auditor, analista | não: está no prompt (`agentes/auditor.md`) |
| **Indução** | de casos repetidos a uma regra provável | memória de todos os MANTIDO/REFUTADO e OK/FALHA entre execuções → confiança, R12, R13 e prioridade de teste | fila + motor | **sim**: `inducao.py` |

A dedução e a indução são feitas pela máquina. A abdução depende do julgamento do agente, guiado pelo método.

### 3.9 Indução: o que as execuções passadas ensinam

A dedução diz o que **segue** das premissas. A indução diz **o quanto confiar** nelas, olhando os casos já vistos.

Toda vez que um agente responde `AXIOMA A1: MANTIDO|REFUTADO` ou `RISCO r: OK|FALHA`, a fila grava um caso em `estado/memoria.jsonl`. A chave é a proposição (`publico_esta_no_instagram`), não o id, então o mesmo axioma usado em fluxos diferentes acumula evidência junto.

**Confiança.** Regra de sucessão de Laplace com decaimento no tempo:

```
confiança = (Σ w · sucesso + 1) / (Σ w + 2)        w = 0,5 ^ (idade em dias / 60)
```

- O "+1 / +2" impede certeza com pouca amostra: 1 acerto em 1 caso dá 0,67, não 1,00.
- O peso w faz um caso de 60 dias valer metade de um de hoje. Uma premissa que era verdade no semestre passado e começou a falhar perde confiança rápido.

**Vereditos** (mínimo de 3 casos; abaixo disso, "pouca evidência"):

| Para | Veredito | Condição | Achado |
|---|---|---|---|
| axioma | frágil | confiança < 0,35 | **R12** média: rebaixe a hipótese ou troque a premissa |
| axioma | instável | entre 0,35 e 0,85 | nenhum: mantenha o teste cedo |
| axioma | consolidado | ≥ 0,85 e ≥ 3 acertos seguidos | **R12** baixa: pode testar com menos frequência |
| risco | recorrente | P(acontecer) > 0,4 | **R13** média: ataque a causa no passo, não só a verificação |
| risco | controlado | P(acontecer) ≤ 0,4 | nenhum |

**Prioridade de teste = raio de queda × (1 − confiança).** Junta dedução e indução: o raio diz quanto cai se a premissa for falsa, e a confiança diz quão provável isso é. A tabela do relatório ordena os axiomas por essa conta.

**A indução nunca cria dogma.** Um axioma consolidado continua axioma. Dogma depende do custo do erro, não da frequência do acerto: mil manhãs de sol não tornam irreversível a chuva. O relatório apenas lembra: "só promova a dogma se errar for irreversível".

Comandos: `python -m aboio inducao` mostra a memória inteira; `python -m aboio auditar <fluxo>` inclui a seção "Memória indutiva" e os achados R12 e R13.

## 4. Rastro completo: um carrossel de ponta a ponta

```
início    fatos = {publico_esta_no_instagram, conteudo_denso_gera_salvamento}       (axiomas A1, A2)
          auditoria: 0 achados; D1 □(publicado → aprovado_humano ∧ fonte_citada ∧ peca_auditada) ok

pesquisa  requer A1 ✓ (modus ponens)
          testa A1 → "AXIOMA A1: MANTIDO" (68% dos comentários do nicho vêm do Instagram, fonte X)
          produz tendencias, fonte_citada

estratégia requer tendencias ✓, A2 ✓
          hipótese: carrossel denso de 6 slides sobre ITBI gera ≥ 2% de salvamento em 48 h
          kill-switch: < 0,8% → volta para formato leve

roteiro → design → curral
          curral: RISCO promessa_de_resultado: FALHA slide 4 "você vai economizar"
          → BLOQUEIO. A fila para. Aviso: "aboio: precisa de você · bloqueado: .../curral"

você      corrige o slide 4 e roda: aboio reabrir <id> roteiro
          ... curral passa: todos os RISCO OK → peca_auditada

portão    aviso: "esperando você: .../portao". Você lê e roda: aboio aprovar <id> portao

publicar  só roda com você presente (dogma □(offline → ¬externo)); agenda no Publora

48 h      vigia acorda (apos_h = 48), analista lê métricas
          testa A2 → salvamento 0,6% → "AXIOMA A2: REFUTADO"
          kill-switch acionado; raio de queda de A2 = estrategia em diante
          retro propõe: rebaixar A2 e criar A3 "conteudo_leve_gera_compartilhamento" testado em metricas
```

---

## 5. O que acontece quando...

| Evento | Detectado por | Efeito na fila | Você recebe |
|---|---|---|---|
| Dogma seria violado pelo desenho | `aboio auditar` | Fluxo não inicia, nem com `--forcar` | Mensagem com a fórmula |
| Brecha estrutural (R1, R2, R3, R7-regra) | `aboio auditar` | Não inicia sem `--forcar` | Relatório |
| Axioma refutado | Agente do `testado_por` | Para; fato sai da base | Aviso com o raio de queda |
| Risco confirmado (`RISCO r: FALHA`) | Agente que `verifica` | Para no passo | Aviso com o motivo |
| `BLOQUEIO:` de qualquer agente | Fila | Para no passo | Aviso com o motivo |
| Portão humano ou efeito externo com você off | Fila | Espera | Aviso "esperando você" |
| Falha técnica do runner | Fila | Tenta de novo; depois `falhou` | Aviso |
| Hipótese refutada | Analista | Fluxo termina; retro propõe mudança | Relatório da retro |

---

## 6. Antipadrões que o método evita

- **Tudo é urgente, tudo é dogma.** O critério de promoção (irreversível, caro, regra externa) impede.
- **Premissa escondida no prompt.** Toda premissa que sustenta passo vira `[[axioma]]` com teste. Senão aparece como R11.
- **Hipótese sem número.** O estrategista entrega hipótese com métrica, prazo e kill-switch, ou o curral bloqueia.
- **"Todo mundo está olhando isso".** Se ninguém tem o risco em `verifica`, ninguém está olhando (R5).
- **Revisão depois do estrago.** Verificar depois de publicar não é revisão, é autópsia (R9).
- **Agente que trabalha a noite toda em círculo.** R8 recusa laço sem saída; a fila tem limite de passos por rodada.
