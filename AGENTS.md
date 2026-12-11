# AGENTS.md

Este repositório é o **aboio**: orquestração de agentes de conteúdo e gestão com auditoria em lógica modal e uma fila que segue trabalhando com o dono off.

- Leia `skills/aboio/SKILL.md` antes de rodar fluxos.
- Cada agente segue `agentes/_base.md` mais o arquivo do seu papel.
- Testes: `python -m unittest discover -s tests`. Precisam passar antes de qualquer commit.
- Mudou um fluxo? Rode `python -m aboio auditar fluxos/*.toml` e mantenha zero achados nos fluxos de `fluxos/` (o exemplo em `fluxos/exemplos/` é quebrado de propósito).
- Código só com a biblioteca padrão (Python 3.11+). Sem dependências novas sem motivo forte.
- `aboio.toml` e `estado/` são locais e não vão para o git.
- Commits sem atribuição a IA.
