---
id: o-corte-que-o-opus-contorna-o-haiku-nao-ve
data: 2026-12-28
area: processo
tipo: premissa-falsa
origem: kit
custo: "mais rodadas de medição antes de escolher o desenho da correção"
gatilho: "medir, pelo claude -p, o que o Claude faz com o texto do gancho cortado acima de 10.000 caracteres"
gatilhos:
  - '(claude(\.exe)?|\$cc)"?\s+-p\b'
  - '--model\s+"?(claude-)?(opus|sonnet|haiku)'
refs:
  - '.claude/hooks/licoes_relevantes.py:759 `LIMITE_DO_AGENTE = 10_000`'
  - 'specs/2026-12-28-correcao-texto-longo-do-gancho/requirements.md, Contexto, E3 e E4'
---

**O que se achava:** que o corte do texto do gancho quase não fazia mal, porque o Claude notava o "Output
too large" e lia o resto sozinho. Foi assim nas quatro primeiras sessões, duas no Opus e duas no Sonnet, com
uma tarefa de um arquivo.

**O que é:** o que o Opus e o Sonnet contornam, o Haiku não vê. Com uma tarefa de quatro arquivos, ele
cumpriu a regra que ficou depois do corte em 1 de 5 sessões; com o texto inteiro, em 3 de 3. O Opus e o
Sonnet a cumpriram em 4 de 4, na mesma tarefa. Com um aviso no topo, o Haiku foi a 9 de 9. O kit não
escolhe o modelo da conversa de quem o usa.

**Como perceber da próxima vez:** a conclusão "o Claude se vira sozinho" veio só do Opus e do Sonnet, ou só
de uma tarefa pequena, em que nada disputa a atenção com o texto. Antes de concluir, rode o mesmo caso no
Haiku, com uma tarefa de vários arquivos, e um controle em que o texto chega inteiro.
