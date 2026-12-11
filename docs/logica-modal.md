# Regras da auditoria modal

Implementação: [`aboio/modal.py`](../aboio/modal.py). Só usa a biblioteca padrão do Python 3.11+.

## Modelo

- **Mundos:** pontos de um caminho pelo fluxo (o passo mais o que já aconteceu).
- **Acesso:** `proximos`. Cada ramo é um futuro **possível**.
- **Proposições:** strings em `produz`, `requer`, `riscos` e `verifica`.
- **□p na entrada de s:** p foi produzido em todos os caminhos de `inicio` até s. É a interseção, uma análise de fluxo de dados do tipo "must", calculada por ponto fixo.
- **◇p na entrada de s:** p foi produzido em algum caminho. É a união, a análise do tipo "may".

Ciclos convergem: □ só encolhe, ◇ só cresce.

## Regras

| Regra | Sev. | Fórmula | Pega |
|---|---|---|---|
| R0 | média | ¬◇s | passo que nenhum caminho alcança |
| R1 | alta | ◇¬p em s, com p ∈ requer(s) | **brecha**: algum ramo chega sem o requisito |
| R2 | alta | ¬◇p em s | requisito que ninguém produz: passo morto |
| R3 | alta/média | ¬□(fim → g) | fluxo pode terminar sem atingir o objetivo |
| R5 | média | ◇r ∧ ¬K(r) | **ponto cego**: risco que nenhum passo seguinte verifica |
| R6 | alta | O(aprovado_humano) antes de `efeito = "externo"` | publicar, enviar ou pagar sem o seu ok |
| R6-offline | alta | □(offline → ¬externo) | agente publicando sozinho enquanto você dorme |
| R7-regra | alta | □(se → entao_antes) | regra sua (`[[regra]]`) violada; `--forcar` passa |
| R7-dogma | alta | □(se → entao_antes) | **dogma** (`[[dogma]]`) violado; nada passa |
| R8 | alta | □◇laço ∧ ¬◇fim | laço sem saída: agente off rodaria para sempre |
| R9 | alta | ◇(externo ∧ ¬K(r)) | caminho até um efeito externo sem verificação, mesmo com vigia em outro ramo |
| R10 | baixa | p ∧ ¬◇uso(p) | produção que ninguém usa (token jogado fora) |
| R11 | média | □a ∧ ¬◇teste(A) | axioma que nenhum passo testa: virou dogma sem você decidir |
| R12 | média/baixa | P(a) da memória | **indução**: axioma frágil (refutado com frequência) ou consolidado |
| R13 | média | P(r) da memória | **indução**: risco que se confirma com frequência, um padrão e não uma exceção |

R12 e R13 vêm de `aboio/inducao.py` e só aparecem quando há casos em `estado/memoria.jsonl`. Detalhes em [pensamento.md §3.9](pensamento.md#39-indução-o-que-as-execuções-passadas-ensinam).

Com qualquer achado **alto**, `aboio iniciar` recusa a execução. `--forcar` passa por cima, **menos** dos dogmas: R6, R6-offline, R8 e R7-dogma.

A explicação completa de axiomas, dogmas e caminhos lógicos está em [pensamento.md](pensamento.md).

## Escrevendo um fluxo

```toml
[fluxo]
nome = "meu-fluxo"
inicio = "a"
objetivo = ["g"]

[[passo]]
id = "a"
agente = "pesquisador"          # arquivo em agentes/<agente>.md; "humano" = você
descricao = "o que fazer"
ferramentas = ["last30days"]
requer = []                     # precisa valer antes (□)
produz = ["x"]                  # passa a valer depois
riscos = ["r"]                  # pode dar errado aqui (◇)
verifica = []                   # riscos que ESTE passo checa (K)
efeito = "leitura"              # leitura | escrita | externo
offline = true                  # pode rodar com você off
apos_h = 0                      # espera X horas após o antecessor
proximos = ["b"]

comando = []                    # passo determinístico: roda isto em vez do modelo

[[regra]]                       # regra: --forcar passa
se = "publicado"
entao_antes = ["fonte_citada"]
motivo = "por quê"

[[dogma]]                       # dogma: nada passa
id = "D1"
se = "publicado"
entao_antes = ["aprovado_humano"]
motivo = "por quê"

[[axioma]]                      # premissa: vale □ desde o início, até ser refutada
id = "A1"
afirma = "publico_esta_no_instagram"
porque = "de onde veio a premissa"
testado_por = "pesquisa"        # passo que responde AXIOMA A1: MANTIDO | REFUTADO
```

## Limites conhecidos

- Ramos são tratados como **alternativas**. Na execução, a fila roda todos os ramos prontos, a menos que o agente escreva `PROXIMO: <id>`. A auditoria é conservadora: se um ramo pode pular a regra, ela acusa.
- A auditoria olha a **estrutura** declarada. Se o passo diz que produz `fonte_citada` e não cita, quem pega é o auditor (curral), não a máquina.
