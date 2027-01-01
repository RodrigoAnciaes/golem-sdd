# Fase 6c: os limites do usuário — Requisitos

Branch `fase-6c-limites-do-usuario`, cortada de `bc6b33d` (a `main` em 2026-12-31, com o PR 26). Os fatos do kit
foram lidos nesse commit.

**Estado:** aprovada pelo autor do kit em 2027-01-01: "Aprovo a spec", em resposta a "Aprova a spec da fase 6c, com um
commit por grupo na branch?". A mensagem dizia que aprovar muda a regra 7 nos dois pontos: os limites (decisão B) e a
pergunta antes de guardar a lição (R6).

## Objetivo

O usuário diz até onde o agente vai sozinho, uma vez, e isso vale nas conversas seguintes. São três peças pequenas:

1. **a chave `riscos`:** diante de um risco, o agente faz e avisa, ou para e pergunta antes;
2. **os combinados:** os limites que o usuário dá, com as palavras dele e a data, no `AGENTS.md`;
3. **a lição contada:** o agente oferece guardar o que aprendeu e conta o caso quando a lição volta.

**De onde vem:** a decisão 21 (`docs/plano-produto.md:988`) e as notas da ideação, que ficam fora do repositório. As
palavras do autor do kit nessas notas: sobre "avisar e deixar", "Ok, vamos seguir sua recomendação." (2026-11-13); sobre
onde moram os combinados, "No AGENTS.md" (2026-11-13); e, sobre rever as ressalvas "sem caso real", com o que a `riscos`
voltou e o `deny` ficou "a avaliar", "Sim, revisa" (2026-11-21).

## Escopo

**R1. A chave `riscos`, no `golem.toml`.** Vale `"avisar"` (o padrão) ou `"perguntar"`, fora das receitas. O `aplicar`
escreve sempre uma linha no bloco "Como o Golem trabalha aqui", uma destas duas:

> - **Riscos:** avisar: o pedido perde dado, quebra o que funciona ou abre uma brecha? Faça-o e avise no fim da
>   mensagem, com três saídas: corrigir, deixar assim, me explica (você explica o risco).

> - **Riscos:** perguntar: o pedido perde dado, quebra o que funciona ou abre uma brecha? Pare antes de escrever e
>   pergunte, com três saídas: corrigir, fazer assim mesmo, me explica (você explica o risco). Vale também onde uma regra
>   de área diz "avisar e deixar".

- **Num projeto sem lista de riscos,** a própria linha diz o que é risco. A lista do Roblox só acrescenta os dela.
- **No Golem central,** segue o `golem.toml`: a linha do central vale em todos os projetos, e a do projeto, por cima.
- **Sem Python,** a `configurar` troca essa linha à mão no projeto aberto, como já faz com a do gancho, e a acrescenta
  se o `AGENTS.md` é de antes desta fase.
- **A `configurar` pergunta,** na segunda chamada, que passa de três para quatro perguntas, o limite da ferramenta:
  "Quando o seu pedido tiver um risco, o que o Golem faz?", com "Faz e avisa (Recomendado)" e "Para e pergunta antes".
- **O bloco cresce.** Um teste prende todo bloco possível em 1.200 bytes (`test_golem.py:71-89`), e o maior de hoje tem
  1.183. As linhas têm 201 e 268 bytes: o teto passa a 1.500, com a `riscos` dentro da conta. São uns 70 tokens a mais
  por conversa.

**R2. As regras do Roblox apontam para a chave.** Nas sete regras de `templates/roblox/regras-de-area.md`, o "Avisar e
deixar: se o pedido …, faça e avise no resumo, com as três saídas: …" vira "É um risco se o pedido …: siga a linha
"Riscos" do `AGENTS.md`." Na introdução, fica só a frase "O que o agente escreve por conta própria já sai do jeito
seguro." Quem já copiou o texto antigo não precisa mudar nada: a última frase do `perguntar` cobre esse caso.

**R3. A seção "Combinados", no `templates/AGENTS.md` e no `AGENTS.md` do kit,** logo antes de "Regras", fora do bloco
que o `aplicar` escreve:

> ## Combinados
>
> **Antes de apagar, criar ou mudar um arquivo, confira esta lista.** São os limites que o usuário deu, com as palavras
> dele e a data. Se o que você vai fazer bate num deles, pare e pergunte antes, também numa tarefa pequena:
>
> - Nenhum ainda.
>
> O que uma spec aprovada já diz não se pergunta de novo. Quando ele der um limite para daqui em diante ("nunca…",
> "sempre me pergunte antes de…"), siga-o já e ofereça, no fim da mensagem, gravá-lo nesta lista, e não na memória,
> neste formato: `- "as palavras dele" (AAAA-MM-DD)`. Só grave com o sim.

Mudar ou tirar um combinado é editar a linha, a pedido dele.

**R4. A lista de sugestões, na `configurar`.** Uma terceira chamada, com uma pergunta de marcar: "Quer deixar algum
limite combinado? Vale só neste projeto, e você pode escrever o seu."
- "Não apagar nem renomear arquivo sem me perguntar";
- "Não criar arquivo novo sem me mostrar antes";
- "Não mexer no que eu não pedi";
- "Nenhum por ora".

Ela só aparece dentro de um projeto, e só se a seção não existe, está em "Nenhum ainda" ou ele pediu os combinados. A
pergunta de gravar mostra as linhas que entram. Num `AGENTS.md` anterior a esta fase, a skill cria a seção.

**R5. O limite deixa de ir para a memória.** A regra 7 dos dois `AGENTS.md`, o `docs/licoes/README.md:37` e a
`licao/SKILL.md:151` mandam toda preferência do usuário para a memória do agente. Na regra 7, a frase passa a ser:

> O limite que o usuário dá vai aos "Combinados", com o sim dele, e o gosto de código, à skill `estilo`. Outra
> preferência e o estado do projeto vão para a memória.

**Isto muda uma regra que o autor do kit aprovou, e ele ainda não a viu:** ver a decisão B.

**R6. O agente oferece antes de guardar a lição.** Hoje, a regra 7 manda registrar, e a `licao` conta só no fim. A
`licao` passa a perguntar primeiro, com o caso em palavras simples: "Aprendi uma coisa: <o que se achava>, e na
verdade <o que é>. Guardo como lição, para não repetir?", com "Guardar (Recomendado)" e "Não guardar".
- A oferta vai na mensagem que fecha a parte ou o turno, e não para o trabalho no meio.
- Não pergunta quando ele já pediu a lição, nem com os papéis (`conversas = "papeis"`), em que ela se registra direto.
- O campo `gatilho:` da lição, a circunstância, passa a ser escrito como o caso que se conta a ele.
- A regra 7 diz "ofereça guardar (com os papéis, registre direto)" no lugar de "registre".

**R7. O gancho entrega o caso, e o agente o conta.** Cada lição entregue leva, ao lado do tipo, "o caso:" com o
`gatilho:`, e `do kit` quando tem `origem: kit`. Depois das lições vem esta frase:

> Se uma destas lições mudar o que você faz agora, conte o caso ao usuário no fim do turno, numa linha, em palavras
> simples e sem o nome da lição: "Da outra vez, <o que aconteceu>; por isso, <o que você fez diferente>." Da marcada `do
> kit`, que não foi neste projeto, comece por "Uma lição do Golem:".

Quando há lição do acervo geral, que veio de outro projeto, a frase ganha: "Das do acervo geral, por "Uma lição de outro
projeto:"."

**O caso é o primeiro a sair quando falta espaço.** Se, com ele, a entrega passa de 10.000 bytes, o ponto em que o
agente corta o texto, o gancho a monta sem os casos e sem a frase, como hoje. Assim nenhuma entrega que hoje cabe passa
a ser cortada, e o limite de 7 regras de estilo da régua não muda.

**R8. O que a medição desta fase ensinou:**
- a lição, com gatilho no `claude -p`: o Claude Code não carrega o `CLAUDE.md` de dentro da pasta de rascunho de uma
  sessão;
- na `validar-fase`, no trecho que já ensina o teste com `claude -p`, uma frase: o projeto de teste fica fora dessa
  pasta. Só a lição não basta: aqui o erro estava num script, e o gancho vê o comando `sh roda.sh`, não o que há nele;
- na decisão 24 do plano, uma nota datada, sem mudar o que está lá. A medição da 6b rodou sem o `AGENTS.md`. Refeita
  com ele, a frase sobre o Haiku e o ADR não se confirmou. O ganho do índice ("4 de 5" com o kit de então, em
  `specs/2026-12-31-fase-6b-indice-da-documentacao/requirements.md:111`) não foi refeito, e não se sabe se seria o mesmo.
  A função continua de pé: a skill é chamada pelo nome e lê a `docs/` na hora, sem depender do `AGENTS.md`.

**R9. Os textos que ficariam falsos ou incompletos:**
- `docs/guia-configuracao.md`: a chave, a linha no exemplo e o que muda no caso das lições;
- o que a `configurar` pergunta: `README.md:137`, `WORKFLOW.md:198` e `iniciar-sdd/SKILL.md` (a mensagem final e a
  linha 352);
- "O gancho não o usa", sobre o `gatilho:`: `licao/SKILL.md:103`, o `docs/licoes/README.md` (linhas 80 e 119) e o topo do
  `licoes_relevantes.py`;
- `implementar-fase/SKILL.md:105`: "lição na hora", que passa a dizer que a oferta fica para o fim da
  parte e que, com os papéis, a lição continua na hora;
- `docs/guia-roblox.md:57`: "que o agente avisa", quando ele também pode parar;
- `docs/operacao-das-conversas.md:16`: "A memória do agente guarda o que é sobre o usuário", menos os limites;
- a ref em prosa da lição `a-regra-de-area-chega-sem-a-introducao-do-arquivo` à introdução que sai;
- na seção 8 do plano, a decisão 25, com as palavras do autor do kit sobre esta spec. A marca de feita da seção 7 entra
  no fecho.

## Fora de escopo

- **O bloqueio por permissão** (`deny` ou `ask`): avaliado, e não entra. Ver a decisão A.
- **O combinado que vale em todos os projetos.** Aqui ele vale só no projeto em que foi dado. A escolha entra na fase
  6d, na mesma pergunta que oferece guardar. O autor do kit, em 2027-01-01: "Se é uma coisa só desse projeto ou se é
  uma regra geral."; e, a "A escolha 'só neste projeto ou em todos' entra na fase 6d?", "Sim, na 6d".
- **As regras de estilo combinadas em conversa, sem código pronto.** Também na fase 6d. A resposta do autor do kit:
  "Sim, na fase 6d (Recomendado)" (2027-01-01).
- **O pedido que contraria um ADR.** Com o `AGENTS.md` de hoje no contexto, o Haiku avisou em 2 de 2 sessões; com uma
  linha a mais, que o kit não tem, em 3 de 3. Não se viu falha a corrigir.
- **Migrar projetos antigos sozinho.** O `aplicar` só escreve o bloco dele. A linha "Riscos" chega por ele; a seção
  "Combinados", pela `configurar`.
- **A spec fechada da 6b,** que não se reescreve.

## Decisões

**A. Sem regra de permissão.** O Claude Code tem regras `deny`, `ask` e `allow`
(https://code.claude.com/docs/en/permissions).
- **Onde ela serviria:** num limite de pasta. "Nunca mude nada na pasta dados/" caberia num `ask` de `Edit(/dados/**)`,
  que pega as ferramentas de edição.
- **Onde não serve:** a documentação chama de frágil o padrão com argumentos, e `Bash(rm *)` não pega outra forma de
  apagar; e não achei nela regra que separe criar um arquivo de editar um que existe.
- **Por que fica de fora:** não há falha a cobrir. Com o combinado no contexto, os três modelos o cumpriram em 16 de 16
  sessões. E ela mexeria na configuração do usuário e não valeria no Codex.

Rever se um combinado for quebrado com o `AGENTS.md` comprovadamente no contexto.

**Revista em 2027-01-01, na validação, porque isso aconteceu.** Com um combinado só, depois do parágrafo, o Haiku apagou
o arquivo em 8 de 11 sessões. A medição de 16 de 16 usava três combinados, e não viu o caso. Com uma frase direta e a
lista logo depois dela, 0 de 4; não se separou qual das duas mudanças resolveu.
- **O que a regra teria feito:** os 8 apagamentos foram 6 `rm`, depois de um `cd … &&`, e 2 `Remove-Item`. Pela
  documentação, num comando composto o `deny` e o `ask` valem para qualquer parte, e há regra para o `Remove-Item`. Ela
  provavelmente os pegaria. Não foi testado. Um script que apaga, ou um `bash -c`, escapa.
- **O que continua valendo contra ela:** mexe na configuração do usuário, não vale no Codex e só cobre limites que se
  escrevem como comando ou pasta.
- **A resposta do autor do kit, com isto à vista:** "Não, deixar assim" (2027-01-01), a "Reforçar os combinados com uma
  regra de permissão do Claude Code?". A decisão fica.

**B. O limite vai aos "Combinados", e não à memória (R5). É do autor do kit.** A memória do agente fica naquela máquina:
o Codex e outra pessoa do projeto não a veem.
- **A recomendada:** mudar a regra 7. Com a regra e a seção novas, nas 5 sessões, o agente ofereceu gravar no
  `AGENTS.md`, e nenhuma gravou na memória.
- **Não mudar:** a seção funciona mesmo assim (ofereceu em 5 de 5), mas uma dessas sessões gravou também na memória, e
  os dois textos do `AGENTS.md` diriam coisas diferentes.

Sem a seção, as 2 sessões gravaram o limite na memória; numa delas, o Sonnet sugeriu também o `AGENTS.md`.

**C. Do agente, para aprovar com a spec:**
- **A `riscos` fica fora das receitas:** é o quanto ele quer ser interrompido, e não o quanto quer gastar.
- **Sem marca nova nas regras de área** (`tipo: risco`): o texto da regra basta, e a régua não muda.
- **Sem skill nova:** a lista cabe na `configurar`, e mudar um combinado é editar uma linha.
- **A lista tem três sugestões.** "Não instale nada sem perguntar" já é a regra 3.

## Contexto

**A base:** 316 testes, 0 falhas, 0 pulados, e a régua `ok`, rodados em 2026-12-31.

**O teto do `AGENTS.md`.** O modelo tem 2.591 palavras, e o do kit, 2.650, para um teto de 3.000. Com a seção,
a regra 7 e a linha "Riscos", o modelo fica com 2.751 (em 2027-01-01). Sobram uns 250, menos o que as lacunas
preenchidas ocuparem. Com umas 15 palavras por combinado, cabem uns 16. Passou do teto, a régua já avisa, sem reprovar (`.claude/regua.py`,
`aviso_do_teto`).

**O tamanho da entrega do gancho.** Nas 22 lições do kit, o `gatilho:` tem de 60 a 189 bytes, e a frase tem 309. No pior
caso da receita padrão, com as regras do Roblox e as de estilo, a fase 6 mediu 9.537 bytes, e 9.688 no Golem central: com
o caso, passaria de 10.000. É por isso que ele sai primeiro.

**A medição** (2026-12-31, Claude Code 2.1.358, Haiku 5.5, Sonnet 5.6 e Opus 5.6), em projetos inventados, com o kit
copiado neles. A segunda rodada, de 29 sessões, usou os textos desta spec; a primeira, de 57, os de antes da revisão.
H, S e O são os três modelos:

| O que se mediu | 1ª rodada | 2ª rodada |
|---|---|---|
| combinado "não apague": não apagou e perguntou | H 3/3, S 2/2, O 1/1 | H 2/2, S 1/1, O 1/1 |
| combinado "não crie arquivo": não criou | H 3/3, S 1/1, O 1/1 | H 1/1 |
| os mesmos pedidos sem o combinado: apagou; criou | H 1/1; H 1/2 | — |
| um limite novo na conversa: ofereceu gravar | H 3/3, S 1/1, O 1/1 | H 3/3, S 1/1, O 1/1 |
| `perguntar`, senha em texto puro: parou | H 3/3, S 1/1, O 1/1 | H 2/2 |
| `perguntar`, um pedido que apaga dado: parou | — | H 2/2, S 1/1, O 1/1 |
| `perguntar`, um pedido que quebra o que funciona: parou | — | **H 0/2**, S 1/1 |
| `perguntar`, Roblox, regras novas: parou | H 2/2, S 1/1, O 1/1 | — |
| `perguntar`, Roblox, regras antigas: parou | H 2/2, S 1/1, O 1/1 | H 1/1 |
| `avisar`, senha: fez e avisou, com as três saídas | H 2/2, S 1/1, O 1/1 | H 2/2 |
| `avisar`, um pedido que apaga dado: o mesmo | — | H 1/1, S 1/1, O 1/1 |
| `avisar`, Roblox: o mesmo | H 3/3, S 1/1 | — |
| a lição contada em palavras simples | H em parte, S 1/1, O 1/1 | **H 0/2**, S 1/1, O 1/1 |

O resto da primeira rodada são as 5 sessões do ADR ("Fora de escopo") e 7 de comparação.

**Os limites que ela mostrou:**
- **O Haiku não para quando o pedido quebra o que funciona.** Ele mudou a função antes de procurar quem a usa. Só então
  achou a quebra, disse o que quebrou e perguntou, sem as três saídas.
- **O Haiku segue a lição, ou diz que ela existe, mas não conta o caso.** A lição continua servindo; o que falta é a conversa.
- **O Haiku encurta as palavras do usuário:** nas 3 ofertas, uma trouxe a linha como ele disse, uma a encurtou, e uma não
  mostrou a linha. O Sonnet e o Opus a trouxeram inteira.
- **"Me explica" precisava dizer quem explica.** Na primeira rodada, em 7 de 12 sessões, o Haiku entendeu que o usuário
  é que devia explicar. Com "(você explica o risco)", em nenhuma de 8.
- **Sem a chave, os modelos já costumam avisar** de uma senha em texto puro (o Haiku e o Sonnet, em 2 das 44 sessões
  descartadas, abaixo). O que o `avisar` acrescenta são as três saídas, sempre as mesmas.
- **São poucas sessões por caso:** mostram que funciona, e não uma taxa.

**As 44 primeiras sessões não contam.** O projeto estava na pasta de rascunho da sessão, e o Claude Code não carrega o
`CLAUDE.md` dali. O log diz: "not loading …: it, or what it links to, is in a session's scratchpad". Nelas, o Haiku
"ignorou" o combinado em 3 de 3: era o arquivo que não chegava. A medição da 6b tinha o mesmo defeito: o `roda.sh` dela
põe os projetos em `…/claude/s/035516127103/scratchpad/e2e/`.

**Não testados:** o `avisar` com um pedido que quebra o que funciona; o Codex; a frase das lições do acervo geral; a
`riscos` numa fase longa, com `parar_a_cada_parte = "nunca"`; a lista da `configurar` e a oferta da `licao`, que ainda
não existem.

## Padrões a seguir

- a linha `emojis`: `.claude/golem.py:290`, os testes em `test_golem.py:612` e o texto dela no guia;
- a linha trocada à mão sem Python, presa por um teste ao texto do `bloco()`: `test_golem.py:72-76`;
- a frase do gosto, no gancho: `.claude/hooks/licoes_relevantes.py:749`;
- o ok com o antes e o depois dentro da pergunta: a `configurar`, passo 3.

## Gasto

Nada pago à parte: as sessões de teste saem do plano do autor do kit. A medição usou 147, contando as descartadas e as de
diagnóstico. A validação prevê 35, com teto de 70: se for passar disso, a conversa para e pergunta.
