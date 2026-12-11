---
id: a-licao-com-gatilho-so-chega-onde-o-gatilho-casa
data: 2026-12-11
area: processo
tipo: premissa-falsa
origem: kit
custo: "uma rodada de revisão da spec da fase 4c: a segunda leitura do revisor refutou a afirmação pelo código"
gatilho: "decidir que lições do kit vão a um projeto do Golem central, ou contar com a entrega de uma lição pela área dela"
refs:
  - '.claude/hooks/licoes_relevantes.py:25 `só é candidata quando um deles casa com a ação`'
  - '.claude/hooks/licoes_relevantes.py:389 `if expressoes:`'
  - '.claude/tests/test_gancho.py:48 `test_licao_com_gatilho_nao_entra_so_pela_area`'
  - 'o relatório do revisor do G3 da fase 4c (2026-12-11): um `sed -n 30,60p docs/guia-roblox.md` trouxe duas lições do Roblox do kit'
gatilhos:
  - '\biniciar-sdd[/\\]SKILL\.md$'
  - 'templates[/\\]roblox[/\\]licoes[/\\]'
---

**O que se achava:** que uma lição do kit com `gatilhos:`, copiada a um projeto do Golem central,
chegaria ali pela área dela (`processo`), mesmo sem nenhum gatilho que casasse no projeto. A
primeira versão da spec da fase 4c dizia isso das quatro lições do Roblox do kit.

**O que é:** a lição com gatilho válido só é candidata quando um gatilho casa com a ação, qualquer
que seja a área; a área só vale para a lição sem gatilho (a regra 1 da docstring do gancho, o
`if expressoes:` da `candidatas` e o teste que confere isso). A segunda leitura do revisor
(2026-12-11) mostrou isso pelo código. No Golem central, os arquivos do kit (o guia do Roblox, o
`validador.md`, o próprio gancho) ficam na pasta do kit, e não no projeto: a lição cujos gatilhos só
casam com eles quase nunca chega a um projeto do central. Ela só chega quando uma ação do projeto
cita o arquivo do kit pelo caminho, como um comando que termina nele, sem aspas (o gatilho testa
também o comando cru; na revisão do G3 da fase 4c, um `sed` do guia do kit trouxe duas delas). Por
isso a `iniciar-sdd` deixa de fora as quatro lições do Roblox do kit, e a cópia (o kit dentro do
projeto), onde esses arquivos estão, leva todas.

**Como perceber da próxima vez:**
1. "Ela chega pela área", dito de uma lição que tem `gatilhos:`: leia os gatilhos, e não a área. Se
   nenhum casa com um arquivo ou um comando do projeto que a recebe, ela não chega.
2. Uma lição do kit cujos gatilhos citam arquivos que só existem no kit (os agentes, o gancho, os
   guias): no modo plugin, ela fica quase sempre muda no projeto, e copiá-la não muda isso. "Nunca
   chega" também é exagero: confira o comando cru, que um gatilho com `$` casa quando o comando
   termina no caminho.
