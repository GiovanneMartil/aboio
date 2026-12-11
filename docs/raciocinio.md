# Raciocínio por passo e exploração criativa

Como decidir entre duas explicações para uma queda de vendas? Uma equipe pode contar leads, outra pode medir o tempo de espera até o atendimento. A escolha do que medir já favorece uma explicação. O Aboio pode pedir uma leitura rival antes de fechar o diagnóstico.

A proposta combina três operações distintas. A auditoria deduz consequências do grafo, a memória estima padrões históricos e o agente formula alternativas. O roteador em [raciocinio.py](../aboio/raciocinio.py) escolhe instruções curtas com regras locais. Ele não tenta provar a verdade de uma hipótese em linguagem natural.

## Ver antes de rodar

Execute na raiz do repositório. Estes comandos não chamam modelos.

```sh
python -m aboio plano fluxos/revisao-semanal-gestao.toml
python -m aboio plano fluxos/carrossel-semanal.toml
python -m benchmarks.contexto
```

O plano mostra candidatos. Só entram no prompt saídas já concluídas. Em cada execução, `estado.json` registra os métodos e o tamanho do último prompt em caracteres por passo. A composição é determinística, sem um agente classificador.

## Configurar

No cabeçalho de um fluxo, acrescente os campos abaixo.

```toml
[fluxo]
nome = "gestao"
inicio = "numeros"
adaptativo = true
limite_contexto = 24000
prioridades = ["confiabilidade dos dados", "impacto no gargalo", "custo de execução"]
```

As prioridades orientam a escolha do agente entre opções admissíveis. Valores inegociáveis continuam como dogmas e portões. A ordem de preferência é uma instrução do prompt. A fila não conhece a utilidade real das opções.

Em cada `[[passo]]`, a ausência de `metodos` usa o padrão por contrato e papel. Uma lista explícita substitui o padrão. Use `metodos = []` para dispensar métodos extras. Cada passo aceita até dois. Humanos, comandos e ações externas não recebem métodos extras.

| Pergunta da tarefa | Métodos disponíveis |
|---|---|
| Qual intenção explicaria a conduta? Que reação mudaria o cenário? | `comportamental`, `estrategico` |
| Que sinal faltou? Qual a origem da afirmação? | `observacional`, `forense` |
| Que conclusão decorre da premissa? Qual a taxa de base? | `deducao`, `inducao` |
| Que causa alternativa explica o resultado? O que inverteria a escolha? | `abducao`, `contrafactual` |
| Qual pré-requisito falta? Onde vai surgir o próximo gargalo? | `reverso`, `sistemico` |
| Como escapar da explicação habitual? | `contrainducao`, `analogia`, `inversao` |

### Inspiração em Feyerabend

A contraindução permite elaborar uma alternativa incompatível com uma teoria aceita mesmo quando a teoria continua funcionando. Essa alternativa pode revelar observações que a explicação anterior sequer procurava. É uma aplicação parcial do pluralismo metodológico de Paul Feyerabend. A limitação de tamanho e a exigência de um teste são escolhas de engenharia do Aboio.

Consulte [Against Method, capítulo 2](https://anarcho-copy.org/libre/paul-feyerabend-against-method.pdf#page=30) e [Paul Feyerabend, Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/entries/feyerabend/). Analogia e inversão são opções complementares de criação.

No passo `diagnostico` da [revisão semanal](../fluxos/revisao-semanal-gestao.toml), a abdução procura causas e a contraindução questiona a explicação dominante ou a própria medição.

```toml
metodos = ["abducao", "contrainducao"]
```

O agente pode omitir a exploração quando ela não muda uma decisão. Se houver uma alternativa relevante, ele entrega uma linha em até 480 caracteres, com quatro campos. Exemplo hipotético para um escritório.

```text
IDEIA: faltam leads | o atendimento está saturado | mais leads reduzem a conversão quando a espera aumenta | comparar conversão por tempo de espera dentro do mesmo canal e período
```

A comparação identifica um sinal a investigar. Para estimar causalidade, teste uma mudança no atendimento com grupos comparáveis. Se a pergunta for de conteúdo, tente `analogia` para transferir o mecanismo de uma área distante ou `inversao` para abandonar uma convenção de formato.

A fila separa a linha `IDEIA:` da entrega antes de encaminhá-la. A hipótese aparece em `python -m aboio status` e fica no estado do passo. Ela não alimenta a memória indutiva, não vira fato, nem altera a rota. A separação vale para a linha marcada. A qualidade, a originalidade e a ausência de outras especulações no texto exigem revisão humana. Uma linha malformada ou sem entrega principal pede intervenção.

Use no máximo um método criativo e apenas na elaboração. A validação rejeita essa escolha em auditorias, testes de axioma, verificações de risco, portões, comandos e efeitos externos.

## Orçamento e pontos cegos

- O contexto inclui predecessores imediatos, produtores de requisitos, fontes de regras e dogmas aplicáveis e origens dos riscos verificados. Declare `contexto_extra = ["roteiro", "design"]` quando o material exato fizer parte da tarefa sem estar expresso nos requisitos. Uma fonte extra é obrigatória. Use passos já concluídos em todos os caminhos.
- O limite conjunto conta caracteres das saídas anteriores, sem os cabeçalhos. O padrão adaptativo é 24 mil. O carrossel reserva 48 mil para preservar a peça. Fonte concluída ausente, fonte extra pendente ou excesso de contexto interrompem o passo antes da chamada. A fila não trunca o material nesse modo.
- Fluxos sem `adaptativo` conservam o histórico anterior, com até 12 mil caracteres de cada saída. O modo ensaio sem runner continua simulando os passos e não fornece evidências de aprovação real.
- R9 procura o caminho mais curto sem verificação até um efeito externo. Um único ramo descoberto é achado alto. A verificação declarada no próprio passo conta para o grafo. Uma resposta do modelo após o efeito não desfaz a ação. Coloque verificações preventivas críticas em um passo anterior e imponha o requisito por dogma.
- Em ambos os modos, falha ou refutação explícita interrompe a fila mesmo sem a linha de bloqueio. O bloqueio persiste entre retomadas. Uma refutação do responsável exige revisar a premissa e iniciar nova execução. Para os demais bloqueios, corrija a causa e reabra o passo bloqueado. Só se pode aprovar um portão humano pronto.
- Em modo adaptativo com runner, cada risco e axioma atribuído exige um veredito válido. A ausência de resposta bloqueia. O parser valida o contrato de saída, sem validar a verdade da evidência.

## Experimento de 72 horas

O benchmark local usa saídas sintéticas, ordem linear dos dois fluxos e a mesma aprovação fictícia. Conta todos os caracteres de prompts destinados a modelos. Não chama ferramentas externas.

| Caracteres por saída de agente | Carrossel, variação | Gestão, variação |
|---|---:|---:|
| 200 | −1,3% | +8,7% |
| 2.000 | −18,3% | −1,0% |
| 8.000 | −27,9% | −9,8% |

O ganho depende do tamanho e das dependências. O resultado não mede tokens faturados nem qualidade.

Para avaliar criatividade, separe 20 diagnósticos anonimizados com desfecho conhecido. Mantenha os desfechos ocultos. Compare `["abducao"]` com `["abducao", "contrainducao"]` sob o mesmo modelo, orçamento, entradas e regras. Alterne a ordem e faça avaliação cega. Conte somente alternativas que mudem o teste ou a decisão e tenham previsão verificável. Registre também erros factuais, violações de dogmas, latência e tokens totais por diagnóstico útil.

Critério proposto para o piloto de 72 horas: manter a contraindução nessa rota se acrescentar pelo menos três diagnósticos úteis em vinte, com até 10% de custo adicional por diagnóstico útil e nenhuma violação de dogma. Sem esse ganho, retirar da rota padrão e preservar a ativação manual. A amostra serve para triagem inicial.
