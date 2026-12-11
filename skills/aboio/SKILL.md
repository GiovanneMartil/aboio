---
name: aboio
description: "Orquestra agentes de conteúdo e gestão por fluxos auditados com lógica modal (aboio). Use para rodar, auditar ou criar fluxo de pesquisa→pauta→peça→publicação, ou retomar o que ficou off."
---

# aboio

Repositório: `D:\aboio`. CLI: `python -m aboio <comando>` rodado de dentro dele.

## Quando usar

- "Roda o fluxo de carrossel / radar / revisão semanal sobre X"
- "Audita esse fluxo", "onde está a brecha", "ponto cego desse processo"
- "Continua o que ficou parado", "o que está esperando por mim"
- Criar um fluxo novo de conteúdo ou gestão

## Passos

1. **Antes de rodar qualquer fluxo:** `python -m aboio auditar fluxos/<f>.toml`. Achado alto → corrija o TOML, não force.
2. **Iniciar:** `python -m aboio iniciar fluxos/<f>.toml --tema "<tema>"` devolve o id da execução.
3. **Andar:** `python -m aboio retomar` (você presente) ou `--off` (só passos offline).
4. **Ver o que espera o humano:** `python -m aboio status`.
   **Ver o que as execuções ensinaram:** `python -m aboio inducao`. Axioma "frágil" (R12): proponha ao usuário rebaixá-lo ou trocá-lo. Risco "recorrente" (R13): proponha corrigir a causa no passo de origem.
5. **Portão:** mostre a saída do passo anterior (`estado/<id>/saidas/<passo>.md`) ao usuário. Só rode `python -m aboio aprovar <id> <passo>` depois que ele disser sim no chat.
6. **Bloqueio:** leia o motivo em `saidas/<passo>.md`. Se o bloqueio já foi resolvido, use `python -m aboio reabrir <id> <passo>`.

## Criando fluxo novo

- Copie um de `fluxos/` e rode `auditar` até ter zero achados altos.
- Todo `efeito = "externo"` precisa de um passo `agente = "humano"` antes e `offline = false`.
- Todo risco precisa de um `verifica` em passo posterior, antes do efeito externo.
- Toda premissa que sustenta passo vira `[[axioma]]` com `testado_por`; o que é inegociável vira `[[dogma]]`.
- Regras e operadores: `docs/logica-modal.md`. Raciocínio: `docs/pensamento.md`. Método: `docs/curral.md`.

## Axioma refutado

A fila para e o aviso traz o raio de queda. Mostre ao usuário a evidência em `saidas/<passo>.md` e proponha: rebaixar o axioma, trocar por outro testável, ou encerrar a execução. Não reabra o passo sem decisão dele.

## Nunca

- Aprovar portão humano sem o sim do usuário.
- Usar `--forcar` sem o usuário pedir.
- Colocar `--dangerously-skip-permissions` no runner.
