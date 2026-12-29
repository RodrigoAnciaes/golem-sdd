---
id: o-numero-da-regra-que-saiu-nao-serve-a-outra
data: 2026-12-29
area: processo
tipo: premissa-falsa
origem: kit
custo: "uma volta na skill `estilo` e na spec da fase 6, já escritas com \"o próximo número livre\""
gatilho: "pôr, tirar ou renumerar uma regra no docs/regras-de-area.md"
refs:
  - ".claude/hooks/licoes_relevantes.py (a marca `regra-N`, em `ja_entregues` e `reivindicar`)"
gatilhos:
  - '\bregras-de-area\.md$'
---

**O que se achava:** que a regra nova podia usar o próximo número livre do `docs/regras-de-area.md`, inclusive o
buraco de uma regra que saiu.

**O que é:** o gancho marca o que já entregou pelo número (`regra-N`), por sessão e por agente. Na validação da
fase 6 (2026-12-29), a regra nova posta no número de uma que saiu não chegou à sessão que já tinha recebido a
antiga; na sessão nova, chegou. A régua diz `ok` nos dois casos, porque o arquivo está certo.

**Como perceber da próxima vez:**
1. Vai pôr uma regra: o número é o maior do arquivo mais um. Não renumere as outras nem encha o buraco.
2. A regra que saiu era a última? O maior mais um repete o número dela: conte também o da que saiu, ou avise que
   a nova só chega numa conversa nova.
3. O texto de uma regra mudou, e o agente segue o antigo: é a mesma marca. Abra uma conversa nova.
