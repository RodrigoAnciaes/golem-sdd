---
id: a-linha-certa-do-exemplo-nao-prova-a-regra
data: 2026-12-30
area: processo
tipo: premissa-falsa
origem: kit
custo: "quatro voltas na skill `estilo`, já revisada e validada, e doze rodadas com o Claude"
gatilho: "uma skill ou um agente que tira uma regra geral de exemplos, ou a prova dela só com código escrito para o teste"
gatilhos:
  - '\.claude/skills/estilo/'
refs:
  - ".claude/skills/estilo/SKILL.md (passo 4, a conferência de cada afirmação da regra)"
---

**O que se achava:** que a regra proposta estava provada quando o exemplo estava mesmo na linha citada. As rodadas
da fase 6, com três programas escritos para o teste, confirmavam: as marcas deles não tinham exceção.

**O que é:** em três programas reais, os exemplos conferiam, mas uma regra de sete dizia mais do que o código
mostrava. "O import pesado ou de um só sistema fica na função, os outros no topo": só a parte do sistema se
sustentava. Noutra rodada, já com a conta pedida, a skill completou a lista de sete com uma regra contada
"cerca de", e em dois dos três programas a maioria dos casos a contrariava. Quem achou as duas foi um agente que
não as tinha proposto.

**Como perceber da próxima vez:**
1. Uma regra tirada de exemplos se confere afirmação por afirmação, com os casos a favor e os contrários listados.
   O arremate da frase ("os outros…") é uma afirmação também.
2. "Uns" e "cerca de" querem dizer que ninguém contou. E um teto ("até 7") vira meta, se o texto não disser que não é.
3. A prova com código feito para o teste só mostra o que se pôs nele. Rode uma vez em código real, e confira com quem
   não propôs.
4. O passo novo pode quebrar uma promessa antiga: ao contar, a busca leu um arquivo que o usuário não tinha apontado.
