---
id: o-claude-md-nao-carrega-na-pasta-de-rascunho
data: 2026-12-31
area: processo
tipo: premissa-falsa
origem: kit
custo: "44 sessões de teste jogadas fora na fase 6c, e a medição da fase 6b feita sem as regras do projeto"
gatilho: "o teste parecia mostrar que o agente ignorava as regras, mas o arquivo delas nem tinha sido lido, porque o projeto de teste estava na pasta de rascunho"
refs:
  - 'specs/2026-12-31-fase-6c-limites-do-usuario/requirements.md'
  - '.claude/skills/validar-fase/SKILL.md'
gatilhos:
  - '(claude(\.exe)?|\$cc)"?\s+-p\b'
---

**O que se achava:** que o `claude -p`, rodado num projeto de teste em qualquer pasta, lia o `CLAUDE.md` (e o
`AGENTS.md` que ele importa) como no projeto de verdade. As fases 6b e 6c puseram os projetos de teste na pasta de
rascunho da sessão.

**O que é:** o Claude Code 2.1.358 não carrega o `CLAUDE.md` que está na pasta de rascunho de uma sessão. O
`--debug-file` diz "[CLAUDE.md] not loading …: it, or what it links to, is in a session's scratchpad". As skills e os
ganchos funcionam ali (o gancho entregou lições em 10 dessas sessões), e por isso nada parece errado. Na fase 6c, o Haiku "ignorou" um limite escrito no `AGENTS.md`
em 3 de 3 sessões; com o mesmo projeto fora dali, cumpriu em 3 de 3.

**Como perceber da próxima vez:**
1. O caminho do projeto de teste tem `claude/…/scratchpad`: mude-o para outra pasta antes de medir.
2. O agente ignora uma regra do `AGENTS.md` em todas as rodadas: antes de culpar o texto, rode com
   `--debug-file <arquivo>` e procure `not loading`. O texto que não chegou não foi medido.
