# O curral: protocolo de orquestração

"Curral" é o nome do método. Nenhum agente sai do curral sem passar pelos portões. A ideia veio dos gerenciadores de sessão de agentes chamados *corral*, mas aqui o foco é o raciocínio, não a sessão: cada fluxo é tratado como um sistema de variáveis, e o objetivo é **reduzir incerteza e instabilidade antes de gastar token ou reputação**.

## As cinco voltas

```
1. MAPEAR      variáveis do problema (estrategista + _base.md: □ ◇ O P K e ponto cego)
2. PROVAR      auditoria modal do FLUXO, antes de rodar (aboio auditar, regras R0–R10)
3. PRODUZIR    agentes executam passo a passo; cada um entrega só o que o passo promete
4. CURRAL      auditor adversarial revisa a ENTREGA (varredura modal + 3 perguntas sistêmicas)
5. FECHAR      portão humano → efeito externo → métrica → retro que altera o fluxo
```

As voltas 2 e 4 são diferentes de propósito:

- **Auditoria do fluxo** (máquina, determinística): acha brecha estrutural. Por exemplo, um ramo que pula a revisão, uma publicação sem aprovação, um laço sem saída, um risco que ninguém verifica.
- **Curral da entrega** (agente auditor, julgamento): acha brecha de conteúdo. Por exemplo, um número sem fonte, uma promessa de resultado, um dado pessoal, cara de IA, ou uma segunda ordem que ninguém viu.

## Por que lógica modal

Um fluxo com ramos tem vários futuros possíveis. A lógica proposicional comum só pergunta "p é verdade?". A modal pergunta **em quais futuros** p é verdade:

| Pergunta | Fórmula | Onde aparece |
|---|---|---|
| Em todo caminho até aqui a peça foi auditada? | □ peca_auditada | R1 |
| Existe algum caminho em que ela não foi? | ◇¬peca_auditada | R1 (a brecha) |
| É obrigatório aprovar antes de publicar? | O(aprovado_humano) | R6 |
| Alguém sabe desse risco antes do estrago? | K(risco) | R5, R9 |
| O fluxo pode rodar para sempre com você off? | □◇laço ∧ ¬◇fim | R8 |

O ponto cego mais comum de fluxo de conteúdo é o ◇: o caminho feliz está certo, mas existe um ramo (atalho, retrabalho, pressa) em que a regra não vale. A auditoria acha esse ramo antes de ele acontecer.

## Retro: o fluxo aprende

O analista termina todo ciclo propondo uma mudança em TOML. Exemplos:

- Um risco que apareceu e não estava no fluxo vira `riscos` no passo de origem e `verifica` no auditor.
- Uma premissa que se mostrou falsa vira `[[regra]]`.
- Um passo que só produziu desperdício (R10) sai.

Você aceita a mudança editando o arquivo e rodando `aboio auditar` de novo.
