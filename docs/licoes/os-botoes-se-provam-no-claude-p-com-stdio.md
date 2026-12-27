---
id: os-botoes-se-provam-no-claude-p-com-stdio
data: 2026-12-26
area: processo
tipo: premissa-falsa
origem: kit
custo: "a fase 4c fechou com os botões da pergunta nova sem prova"
gatilho: "a spec da fase 5 precisava provar uma caixa só de botões, e a validar-fase dizia que no -p não há a ferramenta de pergunta"
refs:
  - '.claude/skills/validar-fase/SKILL.md:49 `a pergunta chega a um script`'
  - 'specs/2026-12-26-fase-5-como-o-kit-fala/requirements.md, Contexto, E2'
  - 'specs/2026-12-11-fase-4c-nucleo-projeto/validation.md:90 `os botões não se provam aqui`'
gatilhos:
  - '(claude(\.exe)?|\$cc)"?\s+-p\b'
  - 'specs/[^/]+/validation\.md$'
---

**O que se achava:** que no `claude -p` não há a ferramenta de pergunta, e que por isso as
respostas vão em texto e os botões de uma skill não se provam ali.

**O que é:** isso vale para o `-p` simples. Com `--input-format stream-json`,
`--output-format stream-json`, `--verbose` e `--permission-prompt-tool stdio` (Claude Code 2.1.358), a
chamada da `AskUserQuestion` sai como um `control_request` do tipo `can_use_tool`, com as perguntas e as
opções. O script responde com um `control_response` que devolve o `input` mais o campo `answers` (o texto
da pergunta e o rótulo escolhido), e a sessão segue como se o usuário tivesse clicado. Pelo mesmo canal
passam os pedidos de permissão, que o script também tem de responder. O pedido do usuário não vai na
linha de comando: vai pelo stdin, como `{"type":"user","message":{"role":"user","content":"…"}}`, e o
stdin fica aberto até o `result`.

**Como perceber da próxima vez:** um critério diz "pelo usuário" só porque a skill pergunta com botões,
ou a transcrição do `-p` traz a pergunta em texto numerado, sem a `AskUserQuestion`. Nos dois casos,
falta o `--permission-prompt-tool stdio`. O que o script não prova é o desenho dos botões na tela.
