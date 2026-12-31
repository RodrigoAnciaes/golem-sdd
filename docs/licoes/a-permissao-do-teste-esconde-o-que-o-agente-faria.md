---
id: a-permissao-do-teste-esconde-o-que-o-agente-faria
data: 2026-12-31
area: processo
tipo: erro-de-diagnostico
origem: kit
custo: "a validação da fase 6b dada por boa com o critério falhando; 17 sessões do Claude a mais"
gatilho: "medir, com o claude -p e uma lista de ferramentas permitidas, quantos documentos o agente abre"
refs:
  - 'specs/2026-12-31-fase-6b-indice-da-documentacao/validation.md'
gatilhos:
  - '--allowed-?tools\b'
---

**O que se achava:** que uma sessão de teste do `claude -p`, com uma lista de ferramentas permitidas, mostra
o que o agente faria. Na fase 6b, o Opus abriu 6 documentos, o limite era 8, e o critério foi marcado como
cumprido.

**O que é:** o comando recusado muda o caminho do agente, e o resultado mede a permissão. O Opus tinha pedido
15 documentos num laço (`for f in …; do cat $f.md; done`); a sessão recusou ("A variable in this command can't
be checked before it runs"), e só então ele escolheu menos. Com a leitura liberada, abriu 18 e 15, e o
critério falhava. O medidor também errou duas vezes na mesma prova: não contou o documento citado depois de
um `cd docs`, nem o título que veio pela ferramenta de busca.

**Como perceber da próxima vez:**
1. Antes de marcar o critério, conte as recusas na transcrição: os `tool_result` com `is_error` curtos, com
   "can't be checked", "cannot be statically analyzed" ou "requires approval". Havendo uma no que o critério
   mede, a sessão não prova.
2. Libere no teste tudo o que só lê, por um gancho `PreToolUse` que aprova só comandos de leitura, e refaça.
3. Contagem zero, ou bem menor que a das outras sessões, pede a leitura da transcrição antes da conclusão: o
   medidor pode não conhecer a forma que aquele agente usou.
