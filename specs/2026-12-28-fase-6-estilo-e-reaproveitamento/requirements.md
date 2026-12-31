# Fase 6: estilo e reaproveitamento — Requisitos

Branch `fase-6-estilo-e-reaproveitamento`, cortada de `e8b58b6` (a `main` em 2026-12-28, com o PR 23) e trazida para
`b7b33f2` (o PR 24, que só mudou o roteiro) antes do G1. Os fatos do kit foram lidos em `e8b58b6`. "Notas" é o `ideacao-fluxo-que-aprende.md`, da conversa de
estratégia, fora do git.

**Estado:** aprovada pelo autor do kit em 2026-12-29 ("Aprovo a spec"), com um commit por grupo na branch. As duas perguntas de produto foram respondidas em
2026-12-29 (ver "Decisões").

## Objetivo

O agente passa a escrever do jeito do usuário e a usar o que ele já tem, em vez de inventar um estilo e
repetir módulos.

**O "pronto" do roteiro** (`docs/plano-produto.md:638`, em `b7b33f2`): com 3 programas do usuário, as regras saem com
exemplos do código dele, e o revisor acusa um módulo duplicado de propósito. Em 2026-12-30, a primeira parte se
dividiu em duas (ver "Decisões").

## Escopo

### R1. A skill `estilo`

- **Quem escolhe os programas é o usuário:** de 3 a 5, pelo caminho, deste projeto ou de outra pasta. A
  skill não procura código no computador e lê só esses arquivos. Com 1 ou 2, ela segue e avisa que as regras
  têm menos base. Sem nenhum, para, e diz que se volta a ela quando houver código. Se um caminho não existe,
  diz qual e pergunta o certo.
- **O que ela olha:** nomes, organização do arquivo, tratamento de erro, tipos, a língua e o jeito dos
  comentários, o tamanho das funções. Num jogo do Roblox, também o `--!strict`.
- **O que vira proposta:** o que se repete em pelo menos dois dos programas (com um programa só, em três
  lugares dele). Quando os programas se contradizem, ela mostra os dois jeitos e pergunta qual vale.
- **Mais de uma linguagem:** a comparação é entre programas da mesma linguagem. A regra que só vale numa diz
  qual é ("Em Python, …").
- **Uma pergunta por regra**, com botões ("É assim", "Não é regra") e o campo livre para corrigir o texto. A
  regra e o exemplo, com `arquivo:linha` e a contagem dos casos que seguem e que não seguem, vão dentro da
  pergunta. Só a aprovada se grava.
- **Cada afirmação da regra se confere no código:** a parte com poucos casos, ou sem os contrários em minoria, sai
  do texto antes da pergunta. Quando um programa segue um jeito e outro, o outro, é contradição, mesmo no
  empate. A conta é de casos listados, só nos arquivos apontados, e sete é o teto, não a meta. O texto que o
  próprio usuário escreve não passa por essa conta, e o exemplo tem de seguir esse texto: a skill troca o que não
  segue e pergunta de novo.
- **Gosto separado de risco.** O que quebra ou abre uma brecha (uma senha no código, um erro engolido) nunca
  vira regra de estilo. A skill diz o risco e o porquê, uma linha cada, no fim, sem mexer nos programas.
- **Formatação pura** (espaços, aspas, largura da linha) não vira regra. Se o projeto já tem um formatador
  configurado, a skill propõe o ajuste nele. Se não tem, ela não instala nada.
- **Mudar depois:** "mude uma regra de estilo" e "tire uma regra de estilo" mostram as que existem e trocam
  só a escolhida; "ponha de volta esta regra de estilo" grava de novo a que saiu. O fecho diz o antes e o depois, onde gravou e como desfazer.
- **Sem Python**, ela grava do mesmo jeito e diz que a régua não rodou. A `catalogo` também.

### R2. A regra gravada

- **O lugar e o formato** são os que o gancho já lê: um bloco `## Regra N — Título`, com `areas: codigo`, no
  `docs/regras-de-area.md` do projeto. O número é o maior do arquivo mais um: o gancho marca a
  entrega pelo número, e o de uma regra que saiu não chegaria à sessão que já a recebeu.
- **A linha nova, `tipo: gosto`**, logo abaixo da `areas:`, separa o estilo do resto. A regra sem ela, como as
  sete de riscos do Roblox, vale como hoje.
- **O exemplo** é uma linha do código do usuário. De um programa deste projeto, leva o arquivo, sem o número
  da linha, que envelheceria. De outra pasta, vai só a linha de código, sem o caminho e sem o nome do outro
  projeto, porque as regras vão ao git.
- **O tamanho:** até 7 regras de gosto, cada uma com até 350 bytes, do título ao fim. É o que cabe na receita
  padrão antes do corte do gancho, junto com as sete do Roblox e as duas maiores lições do kit (ver "Medidas").
  Com 7 gravadas, a skill pergunta qual sai antes de pôr outra.

### R3. O gancho

- **O alcance.** A área `codigo` passa a acender também pela extensão do arquivo, em qualquer pasta. A lista
  cobre as linguagens comuns: `py`, `js`, `jsx`, `mjs`, `cjs`, `ts`, `tsx`, `vue`, `svelte`, `html`,
  `css`, `scss`, `java`, `kt`, `scala`, `go`, `rs`, `c`, `h`, `cc`, `cpp`, `hpp`, `cs`, `rb`, `php`, `swift`,
  `dart`, `lua`, `luau`, `r`, `jl`, `sql`, `sh`, `ps1`, `bat`. O que acende hoje continua acendendo.
- **O efeito a mais:** as lições de área `codigo` sem `gatilhos:` chegam também nesses arquivos. Num arquivo que
  já acendia outra área (`deploy/x.sh`), elas dividem o teto com as dessa área, e o resto vem na ação seguinte.
- **O que fazer com o gosto.** Quando a entrega traz alguma regra de gosto, o gancho põe antes das regras,
  uma vez, esta frase: "As de `tipo: gosto` são o estilo que o usuário aprovou: siga-as no que você escrever.
  Se ele pedir diferente, faça o que ele pediu e avise no fim da parte, com três saídas: corrigir, deixar
  assim, me explica."

### R4. O catálogo: `docs/catalogo.md` e a skill `catalogo`

- **Uma linha por módulo reaproveitável:** o caminho, de um a três trechos da interface copiados do arquivo, e
  o que ele faz:

  ```markdown
  - `app/datas.py` `def proximo_dia_util(` `def dias_uteis_entre(` — dias úteis, pulando os feriados.
  ```

- **Quem monta** é a skill: lê o começo e as declarações dos módulos do projeto, propõe as linhas e grava as
  que o usuário aprovar. Um script que só serve a si mesmo não entra.
- **A pasta de biblioteca pessoal** entra se o usuário disser qual é, com o caminho a partir de `~/`, que não
  leva o nome de usuário da máquina ao git.
- **A busca:** como cada módulo é uma linha, o `grep` por uma palavra devolve a entrada inteira. Não há
  índice à parte: o catálogo é o índice do código.
- **Num jogo do Roblox sem Rojo**, o caminho é o do Studio (`game.ReplicatedStorage.Moedas`), e a skill lê os
  scripts pelo Studio MCP, com o jogo aberto; a skill `estilo` lê os programas do mesmo jeito. Ali, a régua não
  avisa da linha velha: a lista só se refaz a pedido, e a skill diz isso ao gravar.
- **Manter em dia:** no fim da fase, a `implementar-fase` propõe a linha de cada módulo reaproveitável que a
  fase criou.

### R5. A régua confere

No `--gerar` e no `--conferir`:

- **Erro**, como a regra malformada de hoje: duas regras com o mesmo número, porque a segunda nunca chega; e,
  logo abaixo da `areas:`, uma linha `tipo:` com outro valor que não `gosto`.
- **Aviso**, sem mudar o código de saída: mais de 7 regras de gosto, ou uma com mais de 350 bytes; e a
  linha `tipo: gosto` fora do lugar, que faria a regra passar por uma comum.
- **Aviso no catálogo:** as linhas fora do formato, juntas num aviso só; o arquivo que não existe ou não
  se lê; e o trecho da interface que não está mais no arquivo. O caminho do Studio (`game.` seguido de
  maiúscula) a régua não confere; um `game.py` na raiz, sim.

### R6. A conferência no fluxo

- **A entrevista da `spec-de-fase`** pergunta: "Qual programa seu já resolve parte disso?" Quando há catálogo,
  ela o lê antes, depois de a régua o conferir, e cita o que achou.
- **Cada grupo do `plan.md`** ganha uma linha **Reaproveita:** com o que usa do que existe, "nada parecido"
  ou, se cria um módulo com um parecido no catálogo, o porquê.
- **A `implementar-fase`**, com o gancho desligado ou sem Python, manda ler o `docs/regras-de-area.md`. E,
  quando o usuário pede algo fora do estilo no meio da fase, ela anota o pedido na tabela "Alterações de
  escopo" do `plan.md`: o revisor não vê a conversa, e é ali que ele descobre que foi um pedido. No formato curto,
  sem `plan.md`, a anotação vai nas Decisões do `requirements.md`.
- **A regra 10 do `AGENTS.md`** (no modelo e no do kit) passa a citar o catálogo no "Reuse o que existe".
- **O `revisor`** abre o `docs/regras-de-area.md` e o `docs/catalogo.md`, quando existem, e julga assim:

  | O que ele acha | Gravidade |
  |---|---|
  | código fora do estilo, que o agente escreveu por conta própria | importante |
  | código fora do estilo, com o pedido do usuário na spec ou no `plan.md` | menor, com as três saídas |
  | módulo ou função nova que repete o que existe, sem o porquê na spec | importante |

### R7. Como se chega às skills

As duas entram no `README.md` (o mapa das pastas e "Começar") e na tabela "Em volta de tudo" do
`WORKFLOW.md`. A `iniciar-sdd`, ao registrar um projeto que já tem código, diz numa linha que elas existem.

## Fora de escopo

- **A chave `riscos`, os combinados e a lição contada:** fase 6c, que também decide
  como se marca uma regra de risco.
- **O estilo que vale em todos os projetos do Golem central:** fase 6d. Até ela, a regra vale no projeto em
  que foi aprovada.
- **O índice da documentação:** fase 6b. O que o catálogo tem serve a ele, mas nada se generaliza aqui
  (decisão 15).
- **StyLua e Selene:** no jogo sem Rojo, o código não está em arquivo para eles lerem. Ficam para a fase 10.
- **A régua acusar módulo que falta no catálogo:** ela não sabe o que é reaproveitável, e avisaria sobre quase
  todo arquivo.
- **O gancho em arquivo escrito por comando do shell** (`cat > x.py`) e em notebook (`.ipynb`, que tem uma
  ferramenta de edição própria, fora do gancho): continuam como hoje.
- **O roteiro (seção 7):** é da GER; a `validar-fase` só marca a fase.

## Decisões

**Do autor do kit:**
- a divisão: "Três fases" (2026-12-29), a opção A: 6, 6c e 6d, com a 6b logo depois da 6;
- gosto × risco, com avisar e deixar: "Ok, vamos seguir sua recomendação." (2026-11-13, notas, ideia 1);
- o código dele também se indexa: "Esse código vai crescendo, essa documentação vai crescendo. Então, é
  importante que ele seja indexado também." (2026-11-21, notas).

**Do autor do kit, respondidas pela conversa de estratégia em 2026-12-29:**
- o código fora do estilo aprovado: "Depende de quem saiu (Recomendado)". O agente corrige o próprio
  descuido; o que o usuário pediu diferente fica, com uma linha de aviso e três saídas (R3 e R6);
- o catálogo no jogo do Roblox sem Rojo: "Sim, atende os dois (Recomendado)". O agente monta a lista lendo o
  Studio aberto, e o usuário aprova. O custo aceito: no jogo, a lista pode envelhecer sem aviso (R4 e R5).

**Do autor do kit, respondida pela conversa de estratégia em 2026-12-30:**
- a prova da `estilo`, já que ele não tem três programas próprios: "Dividir a prova em duas (Recomendado)". Agora, a
  skill roda em três programas reais de código aberto, de um mesmo autor, que já vêm com o Python, e se confere que
  cada regra se repete no código. Depois, a primeira pessoa com código próprio que usar o kit diz se as regras são o
  jeito dela. O risco aceito: a fase fecha sem ninguém ter confirmado que as regras acertam o gosto de alguém.
  Descartados: esperar essa pessoa, que pararia a fase e as que dependem dela; e usar um código que não é só dele.
  "De um mesmo autor" se conferiu pelo aviso de copyright; outras pessoas também mexeram nesses arquivos.

**Do autor do kit, nesta conversa, em 2026-12-31:**
- o lugar do texto na docstring longa é estilo ou formatação pura: "A", a opção "é estilo". A skill pode propor
  regras assim, e o usuário diz sim ou não a cada uma. Descartado: tratá-las como formatação, fora das propostas.

**Do agente, a aprovar com a spec:**
- **A extensão do arquivo no gancho.** Descartado: uma lista de pastas por projeto no `golem.toml`, que
  pediria a um iniciante configurar o que a extensão já diz.
- **O trecho da interface como prova de que a linha do catálogo está em dia.** É o que a régua já faz com as
  `refs:` das lições (`.claude/regua.py:293`), e serve a qualquer linguagem. Descartado: a régua extrair a
  interface sozinha, que pede um leitor por linguagem; e guardar uma impressão do arquivo, que avisaria a cada
  edição.
- **"Gerado e conferido" quer dizer:** a skill gera as linhas, o usuário aprova e a régua confere. O roteiro
  diz "como a régua faz com as lições"; a diferença é que a régua não escreve o catálogo.
- **O catálogo só avisa, nunca reprova:** uma linha velha não pode impedir o índice das lições.
- **Duas skills, e não uma:** o estilo se aprende poucas vezes; o catálogo cresce a cada fase.
- **Só a marca do gosto.** Descartado: marcar já as regras de risco, porque nada nesta fase usaria a marca.
- **A frase do gosto no gancho, uma vez.** Descartado: repeti-la em cada regra, como as do Roblox, que
  gastaria mais de um terço dos 350 bytes; e deixá-la só na introdução do arquivo, que não chega ao agente
  (lição `a-regra-de-area-chega-sem-a-introducao-do-arquivo`).

## Contexto

**A base:** em `e8b58b6`, `277 passed in 106.18s (0:01:46)`, sem puladas, e a régua `ok`,
rodadas nesta conversa em 2026-12-29.

**O gancho:**
- só reconhece como código o caminho com `src/`, `lib/` ou `tests/` ou um script do Studio
  (`.claude/hooks/licoes_relevantes.py:129-131` e os serviços do place). Medido: `app/main.py`, `main.py`,
  `backend/api/rotas.py`, `frontend/pages/index.tsx` e `cmd/server/main.go` não recebem regra nenhuma. No
  Golem central, a lista é do kit (`README.md:414-415`);
- entrega a regra de área inteira, uma vez por sessão e por agente, e a marca de entrega é o número
  (`:641`). Medido: de duas com o mesmo número, só a primeira chega, e a régua sai com 0;
- não acende a área com `git diff`, `git show` e `grep` (medido). Por isso o revisor tem de abrir as regras
  por conta própria.

**Medidas do tamanho** (2026-12-29, em bytes; o limite é 10.000). A conta usa a função de saída do gancho da
base, com 7 regras de gosto de 350 bytes, a frase do R3, as maiores lições do kit e a linha "(+N ainda não
vistas)". É um pior caso montado, em que as maiores lições saem todas juntas:

| Na mesma ação | 2 lições (`so-eu` e `economico`) | 4 lições (`completo`) |
|---|---|---|
| 7 regras de gosto, num projeto | 4.931 | 6.687 |
| o mesmo, no Golem central, com lições dos dois acervos | 5.082 | 6.838 |
| com as sete do Roblox, num projeto | 9.537 | 11.293 |
| com as sete do Roblox, no Golem central | 9.688 | 11.444 |

Com 8 regras, o último caso da receita padrão já passa (10.027). Acima do limite (a `completo` com o Roblox,
ou o central com o Roblox e ainda o aviso de índice defasado, 10.023), nada se perde calado: o texto abre com
o aviso que manda o agente ler o arquivo inteiro (a correção do PR 23).

**A gravidade de hoje:** o plano diz que código fora do estilo é "importante"
(`docs/plano-produto.md:419`). Depois dele, o autor do kit aprovou avisar e deixar, e as notas concluem que
gosto não pode ser "importante".

**A leitura pelo Studio MCP** não tinha sido testada quando esta spec foi escrita; funcionou em 2026-12-29 (a M3
do `validation.md`). O `script_read` e o `script_search` já são ferramentas do `revisor`
(`.claude/agents/revisor.md:4`).

## Padrões a seguir

- As skills: a `licao` (o formato da regra, o `git add`, a régua e o fecho).
- O conteúdo dentro da pergunta: a `configurar` (lição `o-aviso-entre-duas-perguntas-fica-no-raciocinio`).
- O aviso da régua que não muda a saída: `problemas_de_refs` (`.claude/regua.py:332`).
- O Roblox como parte marcada num arquivo do núcleo: a seção do `revisor` (decisão 18).

## Gasto

Nenhum dinheiro. A validação usa 15 sessões do Claude (13 das rodadas L1 a L5, uma da M2 e uma da M3), no limite
de uso do autor do kit, com o token de teste. Se uma correção pedir, a rodada que falhou se refaz.
Foram 39 (29 da L1 à L5, quatro da L6, cinco da M2 e uma da M3), mais uma de ensaio e três paradas no começo.

## Perguntas em aberto

- **A leitura do jogo pelo Studio MCP funciona como o R4 supõe?** Respondida em 2026-12-29: funciona (M3).
- **Quais são os 3 programas do autor do kit para a prova?** Respondida em 2026-12-30: ele não tem, e a prova se
  dividiu (ver "Decisões").
