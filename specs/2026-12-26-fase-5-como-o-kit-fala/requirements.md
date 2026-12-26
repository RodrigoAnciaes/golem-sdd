# Fase 5: como o kit fala com o usuário — Requisitos

Branch `fase-5-como-o-kit-fala`, cortada de `a27cdc0` (a `main` em 2026-12-26, com o PR 20). Os
fatos do kit foram lidos em `a27cdc0`, salvo onde se diz outro commit.

**Estado:** aprovada pelo autor do kit em 2026-12-26 ("Aprovo a spec"), com um commit por grupo e as 8
sessões de teste.

## Objetivo

Quem usa o Golem passa a ver, sem pedir: em que etapa está e qual é a próxima, onde está cada
documento que precisa ler, o que mudou nas coisas dele e como desfazer, e as respostas no formato que
escolheu, com marcadores coloridos ou só texto (a linha da fase no roteiro,
`docs/plano-produto.md:633`; decisões 10, 12, 16 e 17).

**O "pronto" do roteiro** está "a definir na spec da fase". Esta spec o define assim:
- a resposta à pergunta dos emojis, gravada no `golem.toml` do central, muda as respostas do Claude
  num projeto registrado, e nunca o que ele grava em arquivo;
- registrar um projeto faz as perguntas sempre na mesma forma;
- a spec de uma fase chega ao usuário com a linha da etapa e o link de cada arquivo;
- a `configurar` mostra o antes e o depois, em palavras simples, antes de gravar, e diz como voltar.

## Escopo

### R1. A chave `emojis` (`golem.py`)

- **Os valores** são `"sim"` e `"nao"`. **Sem a linha** (ninguém respondeu), vale o padrão do Claude
  Code: o bloco gerado sai igual ao de hoje, byte a byte.
- **O caminho até o projeto** é o do resto da configuração: o `aplicar` junta o `golem.toml` do central
  e o do projeto (`.claude/golem.py:212-221`) e escreve o bloco "Como o Golem trabalha aqui" do
  `AGENTS.md`, que entra em toda conversa. Provado antes desta spec (ver "Contexto", E1).
- **As linhas do bloco:**
  - com `"sim"`: "- **Emojis:** sim, só nas respostas ao usuário, como marcadores de sentido fixo: ✅
    feito, ❌ falhou, ⚠️ atenção, 🔴 🟡 🟢 gravidade, 💡 recomendação, 📌 decisão, ❓ espera
    resposta. Um por item que merece atenção, não em toda linha. Nunca em código, commits, PRs nem
    arquivos.";
  - com `"nao"`: "- **Emojis:** não use nas respostas ao usuário."
- **A chave vale nos dois níveis**, como as outras: a do central em todos os projetos, a do projeto por
  cima ("só neste projeto"). Ela não depende da receita, mas também não entra na regra "só no
  central" da `projetos_para_terceiros` (`golem.py:115`, `:201-208`).
- **No modo cópia**, que não tem central, ela vale no `golem.toml` do projeto.
- **O `onde`** mostra a chave; sem a linha, diz `emojis: sem resposta (o padrão do Claude Code)`.
- **O `docs/guia-configuracao.md`** ganha a chave na lista e no exemplo, fora da tabela das receitas
  (o `test_o_guia_traz_as_receitas_do_golem_py`, `test_golem.py:226`, confere a tabela).

### R2. A pergunta dos emojis

- **O texto:** "Como você prefere as respostas?", com "Com marcadores coloridos (✅ ⚠️ 💡)" e "Só
  texto". Nenhum recomendado: é gosto.
- **Onde aparece** (a opção A do cartão, escolhida em 2026-12-26): na `iniciar-sdd`, no primeiro registro
  em que o `golem.toml` do central não tem a linha, e só nele; e sempre na `configurar`, para mudar depois.
- **Na `iniciar-sdd`**, a resposta vira a linha `emojis = "sim"` ou `"nao"` no `golem.toml` do central.
  Se a resposta acabou de ser gravada e o registro já tinha outros projetos (um central anterior a esta
  fase), o passo 7 roda o `aplicar --todos`, para ela valer neles.
- **Na `configurar`**, ela entra na segunda chamada, com o revisor e o parar a cada parte, e segue o
  "(o atual)" das outras (`configurar/SKILL.md:92-93`).
- **No modo cópia**, a pergunta aparece só na `configurar`.
- **Na pasta do central** não há `CLAUDE.md`, por decisão da fase 3 (`iniciar-sdd/SKILL.md:276-277`), nem
  `AGENTS.md` (o `criar_central` não o cria, `golem.py:486-500`): o bloco não existe ali. Por isso as três
  skills que rodam nela leem a linha `emojis` do `golem.toml` do central antes da primeira mensagem e a
  seguem nas próprias mensagens. A `configurar` já lê o arquivo (`configurar/SKILL.md:42`). A `iniciar-sdd`
  hoje busca só a linha de terceiros (`:69`) e a `diagnostico`, só o `golem.local.toml` (`:40-49`): as duas
  ganham a busca. Uma conversa solta no central, sem skill, não segue a escolha.

### R3. A forma das perguntas da `iniciar-sdd` (decisão 16)

A opção A do cartão, escolhida em 2026-12-26:

- **Primeiro o nome, em texto**, sozinho, com o turno terminando ali: é de digitar, e a ferramenta de
  pergunta só tem opções. Quem já disse o nome no pedido ("registrar o projeto notas") pula esta parte.
- **Depois, uma chamada só da ferramenta de pergunta**, com todas as de escolher: a pasta, o Roblox, a de
  terceiros (a geral sem a linha, ou a deste projeto com `"sim"`) e a dos emojis, se faltar. São no
  máximo quatro, o limite da ferramenta.
- **Das perguntas do passo 2, só dois casos pedem mais uma parada:** "Sim, tenho" uma pasta (o caminho, em
  texto) e "Sim, às vezes" para terceiros (a pergunta deste projeto, em botões).
- **As outras paradas da skill continuam:** a do projeto que já está no registro (`:58-62`), que vem logo
  depois do nome e antes da chamada das escolhas, e as do git, no passo 3 (`:115-118`).
- **O texto da skill proíbe os dois desvios vistos:** as perguntas de escolher em texto numerado quando
  há a ferramenta, e o nome virando botão.
- **Sem a ferramenta** (o Codex), as mesmas perguntas vão em texto numerado, numa mensagem só.
- A busca da linha do central continua vindo antes, sozinha, com a saída lida (`:73-74`).

### R4. A linha da etapa (P1) e reler a etapa (P2)

- **A fonte é o `WORKFLOW.md`.** Cada seção numerada ganha, logo abaixo do título, a linha pronta, numa
  linha só do arquivo e com este texto:

  | Etapa | A linha |
  |---|---|
  | 0 | > Etapa 0 de 6: preparar o projeto. Por quê: o Golem precisa das regras, das pastas e do registro para trabalhar nele. Depois: constituição (etapa 1). |
  | 1 | > Etapa 1 de 6: constituição. Por quê: o que o projeto é, para quem e com que ferramentas é o que toda spec vai citar. Depois: spec da fase (etapa 2). |
  | 2 | > Etapa 2 de 6: spec da fase. Por quê: o que não está escrito some na próxima conversa. Depois: implementar por grupos (etapa 3), só com o seu ok. |
  | 3 | > Etapa 3 de 6: implementar por grupos. Por quê: um pedaço pequeno por vez é mais fácil de conferir e de desfazer. Depois: revisar e validar (etapa 4). |
  | 4 | > Etapa 4 de 6: revisar e validar. Por quê: quem não escreveu acha o que o autor não vê. Depois: validar a fase (etapa 5). |
  | 5 | > Etapa 5 de 6: validar a fase. Por quê: só rodar cada critério mostra se está pronto. Depois: a próxima fase (etapa 2) ou replanejar (etapa 6). |
  | 6 | > Etapa 6 de 6: replanejar. Por quê: o que se aprendeu muda o que falta fazer. Depois: a próxima fase (etapa 2). |

- **A contagem:** o `WORKFLOW.md` tem sete seções, de 0 a 6 (`WORKFLOW.md:15`, `:26`, `:45`, `:72`,
  `:112`, `:135`, `:155`). A linha usa esses números: "de 6", com a preparação como etapa 0.
- **Reler:** as seis skills de etapa (`iniciar-sdd` 0, `constituicao` 1, `spec-de-fase` 2,
  `implementar-fase` 3, 4 e 5, `validar-fase` 5, `replanejar-roadmap` 6) começam lendo só a seção delas, com
  um `awk` sobre o `WORKFLOW.md` do kit (`${CLAUDE_SKILL_DIR}/../../../WORKFLOW.md`), e conferem com ela o
  que vão fazer: o que entra, o que sai e o que o usuário decide. No plugin, é o do kit, e não a cópia do
  projeto, que envelhece; na cópia, é o da raiz do projeto. Na `implementar-fase`, a seção 3 se relê a
  cada grupo, a 4, antes da revisão, e a 5, ao entrar no grupo de verificação. Na cópia que ainda não tem o
  `WORKFLOW.md`, a `iniciar-sdd` o lê logo depois de copiá-lo (o passo 9); nesse caso, a pergunta do
  `git init`, que vem antes da cópia, sai sem a linha.
- **Onde a linha sai:** no começo do texto da primeira pergunta com botões da etapa e na primeira linha
  de toda mensagem que termina o turno. Nunca como texto solto entre duas ferramentas, que fica no
  raciocínio (ver "Contexto", E3).
- **Na etapa 3**, a linha leva a parte, com o nome dela: "Etapa 3 de 6: implementar por grupos, parte 2 de
  4 (a tela de busca)." O total não conta o grupo de verificação, que é a etapa 5. Com partes pela frente, a
  mensagem leva sempre a linha da etapa 3, também na espera do revisor do grupo, e o "Depois" é a parte
  seguinte, com o nome. Na última, é a etapa 4 ou, com a revisão já feita ou sem nenhuma (a `so-eu`), a
  etapa 5.

### R5. Os links e o antes e depois (T2)

- **Uma convenção nova** no `templates/AGENTS.md` e no `AGENTS.md` do kit (o conciliador confere que os
  dois batem), em "Convenções":

  > **Como falar com o usuário.** Documento criado ou mudado que ele vai ler ou aprovar vem com o link,
  > o caminho como texto (`[specs/x.md](specs/x.md)`; fora da pasta do projeto, o caminho inteiro), e uma
  > linha do que é. Mudança em algo dele (a configuração, uma regra, uma lição, o roteiro) diz o antes e o
  > depois, onde gravou e como desfazer.

- **O caminho é o texto do link** porque onde o link não abre com um clique (o terminal, o Codex) ele
  continua legível.
- **Nas skills que fecham com um documento**, a mesma ordem, no passo de fechar: a `spec-de-fase` e a
  `constituicao` (os links e por qual começar) e a `licao` (o link da lição e da regra, e como desfazer).
- **Nas outras** (`implementar-fase`, `validar-fase`, `replanejar-roadmap`, `adr`, `changelog`), vale só a
  convenção do `AGENTS.md`, que está em toda conversa do projeto.
- **Nas que mudam a configuração ou rodam no central**, onde o `AGENTS.md` não chega: a `configurar`,
  a `diagnostico` e a `iniciar-sdd`. O central fica, normalmente, fora do git, então "como desfazer" diz
  o valor anterior e o pedido que volta a ele, e não "volte pelo git".

### R6. O resumo antes de gravar (T3)

- **O que a fase 1 já faz:** a `configurar` pede o ok com o `golem.toml` inteiro dentro da pergunta
  (`configurar/SKILL.md:111-114`). O arquivo inteiro fica.
- **O que falta:** as palavras simples. O texto da pergunta passa a abrir com o que muda, uma linha por
  mudança ("O revisor: hoje roda uma vez por fase → passa a não rodar"), e diz em que arquivo grava e em
  quantos projetos vale. Se nada muda, a skill diz isso e não grava.

### R7. Os marcadores que o kit manda gravar

A regra do R1 é "nunca em arquivos", e a `constituicao` manda escrever `⚠️ suposição` nos documentos do
projeto (`constituicao/references/legado.md:38`, `SKILL.md:56`). A marca passa a `**Suposição:**`.

## Fora de escopo

- **O "onde está tudo?" (T1)** e o `/golem:comecar`: fase 7.
- **Os ⚠️ das mensagens do gancho** (`gancho.sh:117` e `:121`, `hooks.json`, `settings.json` e
  `licoes_relevantes.py:687` e `:697`): são avisos fixos de falha, e não respostas do Claude.
- **Mostrar as partes do meio com o `parar_a_cada_parte = "nunca"`:** sem fim de turno e sem pergunta,
  não há mensagem em que a linha caiba. Ela sai na pergunta ou na mensagem seguinte.
- **A lista de tarefas do app** mostrar as etapas: a linha basta nos três ambientes.
- **As perguntas das outras skills:** a decisão 16 é da `iniciar-sdd`.
- **O roteiro (seção 7):** a `validar-fase` marca a fase; o resto é da GER.

## Decisões

**Do autor do kit, já tomadas:**
- a pergunta dos emojis: "Sim, passe para as nossas fases, que nós temos que fazer uma pergunta para o
  usuário se ele gostaria que você usasse emojis ou não. Concorda?" (2026-11-13);
- onde se grava: "Na config do central (Recomendado)" (2026-11-21, decisão 12);
- os links: "quando a gente escreve uma spec, tem que ficar claro para ele onde está. Você tem que
  colocar os links do documento. Concorda?" (2026-11-13);
- T2 e T3: "Eu aprovo as três" (2026-11-21; a terceira é o T1, da fase 7);
- P1 e P2: "Aprovo P1 e P2 (Recomendado)" (2026-11-21);
- a forma das perguntas: "Levar ao roteiro" (2026-11-26, decisão 16).

As que não estão no `docs/plano-produto.md` vêm das notas da EST (`ideacao-fluxo-que-aprende.md`, ideias
5 a 8), fora do repositório.

**Do autor do kit, respondidas pela EST em 2026-12-26** (o cartão das duas perguntas desta spec):
- quando a pergunta dos emojis aparece: "No primeiro projeto (Recomendado)", ou seja, uma vez, no registro do
  primeiro projeto, e depois pela `configurar`. Descartado: só na `configurar`, que quem começa pode nunca
  abrir;
- a forma das perguntas do registro: "Nome em texto, resto em botões (Recomendado)". Descartado: tudo em
  texto numerado, que faz digitar todas as respostas; e tudo em botões, com o nome sugerido, que obriga o
  Golem a inventar um nome.

**Do agente, aprovadas com a spec (2026-12-26):**
- **Três estados nos emojis** (sim, não, sem resposta). Descartado: tratar "só texto" como a falta da
  linha. Numa sessão de teste sem a linha, a resposta trouxe um emoji (E2): quem escolheu "só texto"
  precisa da linha. Descartado também: escrever "não" para quem não respondeu, porque isso passaria por
  cima da preferência que a pessoa já tem na configuração global do Claude Code.
- **A preferência vai no bloco do `AGENTS.md`.** Descartado: um `CLAUDE.md` no central (não chegou aos
  projetos, lição `o-claude-md-da-pasta-de-cima-nao-chegou-ao-jogo`) e um gancho de começo de sessão
  (peça nova para o que o `aplicar` já faz). **O custo aceito:** o `AGENTS.md` vai ao git do projeto, e
  num repositório compartilhado a linha vale também para o agente das outras pessoas. A saída é
  `emojis = "nao"` no `golem.toml` daquele projeto, que impõe o "não use" a todos ali: não há valor que
  devolva o "sem resposta" a um projeto só. No central, volta-se ao "sem resposta" apagando a linha (à mão, ou
  pedindo "tire a minha escolha dos emojis" à `configurar`). E
  quem abre a `configurar` só para mudar a receita também responde à dos emojis.
- **A linha da etapa pronta no `WORKFLOW.md`.** Descartado: cada skill com o texto dela, seis cópias que
  divergem.
- **Os números de 0 a 6 ficam.** Descartado: renumerar de 1 a 7, que mudaria o que as specs e as skills
  já citam só para a preparação não ser a etapa 0.
- **A regra dos links e do antes e depois no `AGENTS.md`**, com reforço nas skills de fechar. Descartado:
  um documento novo de "como falar", que o agente teria de lembrar de abrir. O modelo tem 2.521
  palavras, e o teto é 3.000.
- **Uma branch só.** O código é pequeno (o `golem.py`); o resto é texto nas skills, com cada grupo
  revisável sozinho.

## Contexto

**A base:** em `a27cdc0`, `262 passed in 105.99s (0:01:45)`, sem puladas, e a régua `ok`, rodadas nesta
conversa em 2026-12-26.

**Os testes feitos antes da spec** (2026-12-26, Claude Code 2.1.358, Sonnet 5.6, configuração isolada, o
plugin instalado de uma cópia descartável do kit com o protótipo; nada disso está no repositório):

- **E1, os emojis chegam ao projeto.** Com `emojis = "sim"` só no `golem.toml` do central, o `aplicar`
  pôs a linha no `AGENTS.md` do projeto. O mesmo pedido (criar um arquivo e recomendar algo), duas
  rodadas com a linha e duas de controle, sem ela: ✅, 🔴 e 💡 nas duas primeiras, nenhum emoji nas duas de
  controle, e nenhum no arquivo gravado em nenhuma das quatro.
- **E2, os botões se provam sem o usuário.** O `claude -p` com `--input-format stream-json` e
  `--permission-prompt-tool stdio` traz a ferramenta de pergunta, e um script lê as perguntas e responde.
  Isso contradiz a `validar-fase` ("No `-p` não há a ferramenta de pergunta", `SKILL.md:32`) e vira lição
  (regra 7). Foi nesta sessão, sem a linha dos emojis, que a resposta trouxe um 🍵.
- **E3, a linha da etapa em texto solto se perde.** Primeira redação ("a linha vai ao usuário, em texto,
  antes da próxima ação"): as duas rodadas releram a etapa, mas a linha só apareceu em uma, dentro da
  pergunta. O texto entre ferramentas ficou no raciocínio, como na lição
  `o-aviso-entre-duas-perguntas-fica-no-raciocinio`.
- **E4, a redação do R4 e dos links.** Duas rodadas, da "próxima fase" à primeira parte implementada: a
  linha saiu na pergunta, na mensagem da spec e na da parte 1, nas duas (6 de 6), e a mensagem da spec
  trouxe os dois links com o caminho como texto e por qual começar. Um defeito: na parte 1 de 2, o
  "Depois" apontou a etapa 4, e não a parte 2. O R4 já o corrige.

**As perguntas da `iniciar-sdd`:** a variação está em
`specs/2026-11-22-fase-4b-acervo-geral/validation.md:216-219`.

**O custo em tokens:** a linha `"sim"` tem 306 bytes, cerca de 80 tokens por conversa (a 3,8 bytes por
token, `docs/plano-produto.md:25-28`). Ela fica fora do teto de uns 1.200 bytes do bloco (o R4 da fase 1):
com ela, o maior bloco passa dele, e só paga isso quem pediu os emojis.

## Padrões a seguir

- A chave: a `projetos_para_terceiros` (`golem.py:111-115`, `:601-610`), sem a regra "só no central".
- A pergunta feita uma vez: a de terceiros (`iniciar-sdd/SKILL.md:64-81`).
- O conteúdo dentro da pergunta: a `configurar` (`:111-114`) e a `licao`, passo 7.
- O caminho do kit pela pasta da skill: `test_todo_caminho_pela_pasta_da_skill_existe_no_kit`
  (`test_plugin.py:90`).

## Gasto

Nenhum dinheiro. A validação usa 8 sessões do Claude, no limite de uso do autor do kit, com o token de
teste; se uma correção pedir, a rodada que falhou se refaz.

## Perguntas em aberto

Nenhuma. As duas do cartão foram respondidas em 2026-12-26 (ver "Decisões").
