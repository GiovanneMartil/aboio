# Integrações: o que cada peça faz no aboio

O aboio não copia código de terceiros. Ele indica em qual passo cada ferramenta entra, e o agente do passo a chama.

## Pesquisa (pesquisador)

| Ferramenta | Papel | Instalação |
|---|---|---|
| [last30days-skill](https://github.com/mvanhorn/last30days-skill) | Tendência dos últimos 30 dias em Reddit, X, YouTube, TikTok, HN e outras fontes | `/plugin marketplace add mvanhorn/last30days-skill` → `/plugin install last30days` |
| [jev-social](https://github.com/socai-io/jev-social) | Pesquisa só-leitura com citação em Instagram, TikTok e LinkedIn pelo seu Chrome | `npx github:socai-io/jev-social#v0.1.13 onboard` (Node 22+) |
| [instagram-skills](https://github.com/sergebulaev/instagram-skills) | `ig-hook-extractor`, `ig-audience-insights` (e o resto no roteirista) | já instalado (plugin) |
| [instagram-scraper](https://github.com/drawrowfly/instagram-scraper) · [instagram-crawler](https://github.com/huaying/instagram-crawler) | Perfis públicos e volume pequeno, quando o jev-social não cobre | já clonados em `~/repos` |
| [instagram-scroller](https://github.com/Saurabhkg03/instagram-scroller) | Rola o feed até o fim (script de console, 2022) | só referência: rolagem automática pode violar os termos do Instagram |
| [sharp-search](https://github.com/Belluxx/sharp-search) | Busca na web via MCP | já ligado no Antigravity |

## Conteúdo, design e publicação

| Ferramenta | Papel |
|---|---|
| instagram-skills | `ig-carousel-planner`, `ig-caption-writer`, `ig-humanizer`, `ig-hashtag-strategist`, `ig-repurposer`, `ig-content-planner`, `ig-profile-optimizer` |
| [Impeccable](https://github.com/pbakaus/impeccable) | `/impeccable critique` e `audit` no designer e no curral (`npx impeccable install`) |
| Publora (MCP) | Agendar ou publicar, só depois do portão humano |

## Skills da sua casa

Skills privadas (marca, tom, métodos de curso) e regras de casa ficam em `agentes/local/<papel>.md`, ignorado pelo git. O aboio junta esses arquivos ao prompt de cada agente, então nada disso precisa ir para o repositório.

## Trabalhar com você off: vigia + avisos

| Peça | O que é | Como entra |
|---|---|---|
| **vigia** (`aboio retomar --off`) | Implementação própria para Windows | O Agendador de Tarefas roda a fila a cada N minutos. Só passos `offline = true` rodam. Portão humano e efeito externo param a fila e **avisam você** (toast, ntfy, Telegram ou webhook). |
| [sleepy-agent](https://github.com/Shadow-Alex/sleepy-agent) | Inspiração do vigia | Espera o trabalho longo terminar e manda "continue" sem gastar token em polling. O original só roda no Codex Desktop + macOS. O aboio leva a ideia para Windows e qualquer CLI (Claude, Codex). |
| [ponytail](https://github.com/DietrichGebert/ponytail) | Disciplina de "dev sênior preguiçoso": a menor mudança completa | Vai na `agentes/_base.md` (nível lite). Ele **não** avisa nem retoma: quem faz isso é o vigia. Para o modo completo, instale o plugin (`npm i -g @dietrichgebert/ponytail` ou `.claude-plugin`). |

## Orquestração entre agentes

| Ferramenta | Relação |
|---|---|
| [herdr-jev](https://github.com/flaviomartil/herdr-jev) | Triagem multi-modelo (Triad). O runner do aboio pode chamar o Herdr em vez de `claude -p`. |
| [herdr-waha](https://github.com/flaviomartil/herdr-waha) | Canal WhatsApp: use como `webhook` de aviso, ou para aprovar pelo celular. |
| [ralph-jev-gauntlet](https://github.com/flaviomartil/ralph-jev-gauntlet) | Mesmo espírito do curral (crítico cego), para código. |

## A máquina onde os agentes rodam

| Ferramenta | Papel | Instalação |
|---|---|---|
| [LazaScope](https://github.com/kimineechan/LazaScope) | Retrato só-leitura do Windows: o que inicia sozinho, o que roda, o que conecta, proteções e saúde, com 61 regras que explicam o que merece um segundo olhar. No aboio é o passo `retrato` do fluxo [`maquina-vigiada`](../fluxos/maquina-vigiada.toml): antes de deixar agentes sozinhos, compara a máquina com um retrato base e o auditor decide se ela está liberada. | Baixe o zip da [release](https://github.com/kimineechan/LazaScope/releases/latest), confira o SHA-256, ponha `lazascope-cli.exe` no PATH e tire a base: `lazascope-cli.exe report estado\lazascope-base.json` |
