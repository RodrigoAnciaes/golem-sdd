# Fase 4c: o núcleo fala "projeto"; o Roblox é um extra — Requisitos

Branch `fase-4c-nucleo-projeto`, cortada de `b58e0bd` (a `main` em 2026-12-11, com o PR 18 do
roteiro). Os fatos do kit foram lidos em `b58e0bd`, salvo onde se diz outro commit.

**Aprovada** pelo autor do kit: "Aprovo" (2026-12-11), com um commit por grupo na branch da fase.

## Objetivo

O kit é para dois usuários: o autor do kit, em uso geral (qualquer projeto dele, e não só jogo), e
os amigos dele, que fazem jogos no Roblox com pouca instrução (`docs/plano-produto.md:12-19`). Hoje
o núcleo fala "jogo" no disco, nos comandos e nas perguntas. Esta fase troca isso por "projeto" e
deixa o Roblox num extra, escolhido ao registrar o projeto (decisão 17, `docs/plano-produto.md:904-924`;
a linha da 4c no roteiro, `:627`).

**O "pronto" do roteiro** está "a definir na spec da fase" (`docs/plano-produto.md:627`). Esta spec
o define assim:
- o `golem.py central` cria o `projetos.md` e a `projetos/`, e não cria mais nem o `jogos.md` nem a
  `jogos/`. O `registrar` escreve no `projetos.md`, e a chave do central é
  `projetos_para_terceiros`;
- o `registrar --roblox` grava `sim` na coluna `Roblox` do registro, e o `onde` mostra essa marca;
- a `iniciar-sdd` pergunta, ao registrar, se o projeto é um jogo do Roblox. Com o "não", o projeto
  não recebe nada do Roblox: nem os modelos, nem as lições do Roblox. Com o "sim", liga o extra (R4)
  e grava a marca;
- fora do extra, os arquivos do núcleo não falam "jogo", "place" nem "Studio", com as exceções
  que os casos da busca do `validation.md` listam. A principal são as partes que só valem num
  projeto do Roblox, que levam "Roblox" no título. Essas partes ficam nos arquivos do núcleo, o que
  se afasta da letra do roteiro (ver "Decisões").

**Sem migração.** A pergunta "Você ou algum amigo já usa um Golem central de verdade, com projetos
registrados?" teve a resposta "A: ninguém usa; sem migração (Recomendado)" (o autor do kit,
2026-12-11, decisão 17, `docs/plano-produto.md:915-916`). O kit não lê o `jogos.md`, a `jogos/` nem
a chave `jogos_para_terceiros` de um central antigo, e não os converte.

## Escopo

### R1. O registro e o central (`golem.py`)

| Hoje (`b58e0bd`) | Depois |
|---|---|
| `REGISTRO = "jogos.md"` (`.claude/golem.py:383`) | `projetos.md` |
| a pasta `jogos/` do central (`:494-496`) | `projetos/` |
| a chave `jogos_para_terceiros` (`:111`, `:115`) | `projetos_para_terceiros`, com o mesmo `nao` sem a linha |
| o cabeçalho `\| Jogo \| Pasta \| Registrado em \| Para terceiros \|` (`:388`) | `\| Projeto \| Pasta \| Registrado em \| Para terceiros \| Roblox \|` |
| o título "Os jogos do Golem" e o comentário "registrar um jogo" (`:385-386`) | "Os projetos do Golem" e "registrar um projeto" |

- **A coluna `Roblox`** é a marca do extra. Ela vale `sim` ou `não`, e só `sim` liga o extra, sem
  diferenciar maiúsculas (`Sim` vale `sim`): outro valor escrito à mão vale `não`. A coluna `Para terceiros` segue a regra contrária, em que só `não`
  desprotege (`golem.py:457-459`): ali, o erro de digitação não pode desproteger o projeto, e aqui
  não há o que proteger.
- **O `registrar <pasta> [--nome <nome>] [--terceiros] [--roblox]`.** O `--roblox` marca o projeto.
  Rodado de novo sem ele, a marca fica, porque desmarcar é à mão, no `projetos.md`. É a mesma regra
  do `--terceiros` (`golem.py:529-533`).
- **Só o registro de cinco colunas.** O `projetos.md` é um arquivo novo, e não há central antigo a
  ler (sem migração). Por isso saem as leituras da tabela de três e de quatro colunas
  (`_CABECALHOS`, `:393-394`; `_linha_do_registro`, `:445-459`; a passagem a quatro colunas em
  `_registro_com`, `:501-525`). No caminho sem Python, a `iniciar-sdd` escreve as cinco células
  (R3).
- **O `onde`** (`golem.py:573-590`), no modo plugin, ganha a linha `roblox: sim` ou `roblox: não`
  logo abaixo da de "para terceiros". Fora do registro, a linha diz "fora do registro".
- **As mensagens, o `USO` e os comentários** (`:5`, `:30`, `:195`, `:379-399`, `:440`, `:486-590`,
  `:623-812`) dizem "projeto". Os nomes internos também mudam: `jogo_do_registro` passa a
  `projeto_do_registro`, e a etiqueta `"jogo"` do `_linha_do_registro`, a `"projeto"`. Mudam porque
  o roteiro pede a troca "no `golem.py`" (`docs/plano-produto.md:627`), e porque código e tela
  falando línguas diferentes confundem quem mantém o kit.
- **A conferência do `subir`** (`_cita_o_projeto`, `:661-691`) continua recusando a ref `game.…`,
  porque a lição de um projeto do Roblox pode citar um script do place. A mensagem passa a "cita um
  script do place do Roblox".

### R2. O gancho e a régua

- **O gancho** (`.claude/hooks/licoes_relevantes.py`):
  - a docstring dos dois acervos (`:34-38`), os comentários (`:368-383`) e o título do bloco do
    acervo geral, que passa de "valem para todo jogo" (`:743`) a "valem para todo projeto";
  - **a leitura do Studio MCP fica como está**: o `multi_edit` e o `execute_luau` (`:14-15`, `:587`),
    os serviços `game.…` em `POR_CAMINHO` (`:136-144`) e o matcher `^mcp__.+__(multi_edit|execute_luau)$`
    (no plugin, `.claude/hooks/hooks.json:27`; na cópia, `.claude/settings.json:28`). Num projeto
    sem Roblox, o matcher só casa com um servidor MCP que tenha um `multi_edit`, e aí o gancho lê o
    caminho como lê o de um arquivo, sem nada do Roblox. O que muda é o
    texto: o comentário e a docstring dessas partes dizem que elas são do extra Roblox.
- **O `gancho.sh`** não fala "jogo" (a busca não acha nada nele). Não muda.
- **A régua** (`.claude/regua.py`): a docstring (`:26-31`) e as mensagens do aviso de divergência
  (`:373-397`, "a lição deste jogo mudou" e "subida de novo por outro jogo") passam a "projeto". O
  `game.…` das refs (`:294`, `:300`) continua sem conferência, com o comentário dizendo que é do
  Roblox.

### R3. A `iniciar-sdd` pergunta pelo Roblox

- **O texto da skill** passa a "projeto": a descrição, o título, o "Lê/Escreve", as perguntas do
  passo 2, a `projetos/<nome>/` do passo 3, o `projetos.md` e o caminho sem Python
  (`.claude/skills/iniciar-sdd/SKILL.md:1-216`). A descrição mantém também o gatilho "registrar um
  jogo", para quem faz jogo no Roblox pedir com as próprias palavras.
- **A pergunta nova**, no passo 2, depois da pasta e antes da de terceiros: **"Este projeto é um
  jogo do Roblox?"**, com dois botões, "Não" e "Sim, um jogo do Roblox (o Golem prepara o projeto
  para o Roblox Studio)", sem "(Recomendado)": o autor do kit responde não, e os amigos, sim. O
  texto foi aprovado pelo autor do kit: "A: esse texto (Recomendado)" (2026-12-11, pela EST).
- **Com o "sim"**, o `registrar` do passo 5 leva o `--roblox`, e o passo novo do R4 roda depois do
  passo 4.
- **Projeto já registrado**, com o pedido de "conferir o que falta" (`:53-54`): a marca da coluna
  `Roblox` diz se o extra entra na conferência. Se a marca é `não`, a skill pergunta de novo se o
  projeto é um jogo do Roblox: quem respondeu "não" por engano marca pelo mesmo caminho, com o
  `registrar --roblox`.
- **A pergunta de terceiros** muda as palavras: "Você costuma fazer projetos para estúdios ou outras
  pessoas?" e "Você faz este projeto para você mesmo [...]" (`:68-81`), com a linha nova da chave
  (`projetos_para_terceiros`) na busca (`:60-63`).
- **O caminho sem Python** (`:166-178`) escreve a linha de cinco células, com o cabeçalho
  `| Projeto | Pasta | Registrado em | Para terceiros | Roblox |` e o separador `|---|---|---|---|---|`.
- **As lições do Roblox do kit não vão a projeto do central.** Hoje o passo 4 copia toda lição do
  kit (`:124`), inclusive as do Roblox. O passo passa a copiar todas, menos as quatro abaixo, nem
  com o "sim":
  - `o-studio-nao-acessa-o-datastore-por-padrao`;
  - `o-studio-recusa-salvar-a-copia-com-a-sessao-antiga-aberta`;
  - `o-agente-cria-script-pelo-execute-luau-sem-caminho`;
  - `proibir-pelo-efeito-deixa-a-brecha-do-que-nao-tem-o-efeito` (o caso e o "Como perceber" 2 são o
    validador num place).

  **Por quê, nem com o "sim":** os gatilhos dessas quatro só casam com arquivos do kit (o
  `guia-roblox.md`, o `validador.md`, o `licoes_relevantes.py`), e a lição com gatilho só chega
  quando um deles casa, qualquer que seja a área (`licoes_relevantes.py:23-26`, `:384-389`; o teste
  `test_licao_com_gatilho_nao_entra_so_pela_area`, `test_gancho.py:48`). No Golem central, esses
  arquivos ficam no kit, e não no projeto: copiadas, elas quase nunca chegariam pelo gancho em
  projeto nenhum, do Roblox ou não (só uma ação que cita o arquivo do kit pelo caminho, como um
  comando que termina nele, casa o gatilho; a revisão do G3 mostrou isso). Sem elas, o projeto
  "não" fica sem nada do Roblox. O que elas ensinam ao usuário do Roblox já está no extra: o `DataStore` no Studio está no `docs/guia-roblox.md`, seção 3,
  e no `templates/roblox/comandos-reais.md`. A escolha geral das lições que o kit entrega é da fase
  7 (decisão 6).

  A primeira versão desta spec dizia que elas chegariam pela área `processo`. A segunda leitura do
  revisor refutou isso pelo código, e a armadilha vira lição no G3 (regra 7).

  **Os números dos passos** da `iniciar-sdd`, nesta spec, são os de antes do G3. O G3 pôs o extra
  Roblox como passo 5: registrar passou a 6, o índice a 7, o fecho a 8 e a cópia a 9.
  - A `o-git-bash-troca-o-barra-c-do-cmd-por-c` fica geral, porque os gatilhos dela
    (`\bmcp\s+add\b` e o `cmd /c`) casam em qualquer projeto no Windows. O caso dela foi o Studio.
  - A `a-regra-de-area-chega-sem-a-introducao-do-arquivo` cita o Roblox só como exemplo, e também
    fica geral.

  As quatro continuam no `docs/licoes/` do kit, porque o próprio kit ainda mexe no Roblox e o gancho
  do kit as entrega ali. Na cópia (o passo 8, abaixo), o `validador.md` e o `licoes_relevantes.py`
  estão no projeto, e ali elas disparam.
- **O modo cópia** (o passo 8, `:192-208`) não pergunta pelo Roblox, porque lá não há registro.
  Ele continua copiando **todas** as lições do kit, como hoje, e o passo 8 passa a dizer isso: o
  "como no passo 4" (`:198`) deixaria de fora as quatro. Quem faz jogo na cópia segue a seção 2 do
  `docs/guia-roblox.md`, como hoje (ver "Fora de escopo").

### R4. O que o "sim" liga

O autor do kit escolheu: "A: prepara sozinho (Recomendado)" (2026-12-11, pela EST).

Hoje, quem faz um jogo segue à mão a seção 2 do guia (`docs/guia-roblox.md:37-56`), e a
`iniciar-sdd` não copia nada de `templates/roblox/` (`iniciar-sdd/SKILL.md:116-129`). Com o "sim",
a skill faz essa seção sozinha, só com o que falta e sem sobrescrever nada:
- troca o bloco "Comandos reais" do `AGENTS.md` do projeto pelo
  `templates/roblox/comandos-reais.md`. O bloco vai da linha `## Comandos reais` à linha `---`
  seguinte (`templates/AGENTS.md:38-62`). A troca só acontece se o bloco for igual ao do
  `templates/AGENTS.md` do kit. Se não for (um projeto vivo, com os comandos preenchidos), a skill
  mostra a diferença e pergunta, como manda a restrição dela (`:212`);
- copia o `templates/roblox/tech-stack.md` para `specs/tech-stack.md`, com `cp -n`. A `constituicao`
  hoje não diz o que faz com um `specs/tech-stack.md` que já existe (`constituicao/SKILL.md:10`,
  `:30-40`). Por isso ela ganha uma linha no G3: se o arquivo já existe, ela parte dele e mostra a
  diferença antes de gravar;
- copia as lições de `templates/roblox/licoes/` para `docs/licoes/`,
  e o `templates/roblox/regras-de-area.md` para `docs/regras-de-area.md`;
- o `git add` e a régua do passo 6 já cobrem as lições novas, e o `git add` passa a incluir o
  `docs/regras-de-area.md`;
- no fecho, manda à seção 1 do guia, a de preparar o Studio, que fica com as mãos do usuário, e diz
  onde está o executor de testes (`<pasta do kit>/templates/roblox/Executor.luau`).

A seção 2 do guia passa a dizer que, no Golem central, a `iniciar-sdd` faz isso, e que à mão fica só
o caso da cópia.

### R5. As outras skills, os agentes e os documentos

O que fala "jogo" no sentido de "projeto" passa a "projeto". O que só vale no Roblox fica onde está,
com "Roblox" no título da seção. O inventário (a busca do `validation.md`, em `b58e0bd`):

| Arquivo | O que muda |
|---|---|
| `.claude/skills/licao/SKILL.md` (30 linhas) | "jogo" → "projeto"; o exemplo do DataStore fica, como exemplo do Roblox; o "o que está em jogo" (`:229`) vira "o que se decide"; o exemplo "o jogo 'Obby'" (`:277-279`) vira "o projeto 'Obby'" |
| `.claude/skills/configurar/SKILL.md:11-162` | "todos os jogos", "só neste jogo" → "projetos", "só neste projeto" |
| `.claude/skills/diagnostico/SKILL.md:12`, `:42` | "jogo" → "projeto" |
| `.claude/skills/sessao-gerente/SKILL.md:16` | "todos os jogos" → "todos os projetos" |
| `.claude/skills/iniciar-conversa/SKILL.md:80` | "todo jogo" → "todo projeto" |
| `.claude/skills/implementar-fase/SKILL.md:32` | "jogo" → "projeto" |
| `.claude/skills/validar-fase/SKILL.md:82-83` | "o jogo no Studio" → "uma tela num editor (no Roblox, o jogo no Studio)" |
| `templates/fase/validation.md:27-28` | "um jogo no editor (o Studio, no Roblox)" → "uma tela num editor (no Roblox, o jogo no Studio)" |
| `.claude/agents/revisor.md:43-49`, `validador.md:16`, `:47-69`, `:97` | as seções "Código num place do Roblox Studio" ficam, com "Só num projeto do Roblox" na primeira linha; a `:16` e a `:97`, fora da seção, passam a dizer "num place do Roblox"; as ferramentas `mcp__Roblox_Studio__*` ficam no `tools:` (abaixo) |
| `WORKFLOW.md:19-21` | "registrar um jogo", "o jogo" → "projeto" |
| `README.md` (53 linhas, `:95-421`) | "jogo" → "projeto", "Registrar um jogo" (`:140`) → "Registrar um projeto", o `jogos.md` e a `jogos/` do "Mapa das pastas" (`:359-360`), a pergunta do Roblox no registro (`:144-149`) e, no "O que vai para o jogo" (`:159-166`), que os modelos e as lições de `templates/roblox/` só vão com o extra, e que as quatro lições do Roblox do kit não vão a projeto do central (R3). Ficam as linhas do Roblox (`:257-258`, `:363`, `:382`) |
| `docs/guia-configuracao.md:4`, `:64-68`, `:82-88` | "jogos" → "projetos", a chave `projetos_para_terceiros` |
| `docs/guia-roblox.md` | só a seção 2 (R4) e o "registrar um jogo" (`:39-40`), que vira "registrar um projeto" e responder "sim" ao Roblox. O resto fala do jogo e do place, e fica |
| `docs/licoes/README.md:18`, `:86`, `:99-100`, `:131-140` | "jogo" → "projeto" |
| `docs/licoes/o-claude-md-da-pasta-de-cima-nao-chegou-ao-jogo.md` | o texto passa a "projeto". O caminho das rodadas fica como foi, com a nota: "num projeto de `~/Golem/jogos/` (a pasta que hoje é `projetos/`)", porque a evidência é daquela pasta (`:8`, `:22`). O id fica (abaixo) |
| `.claude-plugin/plugin.json:4`, `marketplace.json:6` | "pensado para quem começa no Roblox. [...] liga só nos jogos registrados" → "para qualquer projeto, fácil para quem começa, com um extra para o Roblox. [...] liga só nos projetos registrados" |
| `AGENTS.md:12-13` e o par dele em `.claude/tests/test_conciliar.py:51-52` | "pensado para desenvolvedores de Roblox iniciantes" → "para qualquer projeto, fácil para quem começa, com um extra para o Roblox" |
| `.claude/tests/test_conciliar.py:127`, `:130` | o motivo "no jogo" → "no projeto" |
| `.claude/tests/test_credito.py:6` | a docstring: "a cada jogo" → "a cada projeto" |
| `.claude/skills/constituicao/SKILL.md` | uma linha: com o `specs/tech-stack.md` que já existe (o do Roblox, posto pela `iniciar-sdd`), parta dele e mostre a diferença antes de gravar (R4) |
| os testes do `golem.py`, do gancho e da régua, e o `conftest.py:186-218` | os nomes no disco, as mensagens que eles conferem, os nomes dos testes e o `plugin.jogo` do fixture passam a "projeto". Os testes do Studio MCP (a seção de `test_gancho.py:1050-1179`) ficam |

**Os agentes e o Studio MCP.** As ferramentas `mcp__Roblox_Studio__*` ficam no `tools:` do revisor
e do validador. Num projeto sem o servidor do Studio, elas só não aparecem: nesta máquina, o
`revisor` carrega com o `Roblox_Studio` desconectado. O plugin carrega todos os agentes em todo
projeto, então dois agentes só para o Roblox apareceriam na lista de todo mundo (ver "Decisões").

**Os ids das lições não mudam**, inclusive o `o-claude-md-da-pasta-de-cima-nao-chegou-ao-jogo`. O id
é a chave estável do índice (decisão 13), e as specs e o `README.md:355` o citam.

**Ficam como estão:** os modelos de `templates/roblox/`, as lições de `templates/roblox/licoes/`, as
quatro lições do Roblox do kit (R3), o texto das outras lições do kit (fora a `o-claude-md-…`, acima), as `specs/` das fases já feitas e o `docs/plano-produto.md`. As
specs, o plano e as lições são registro do que se decidiu e do que se viu, com as palavras da
época. A `o-git-bash-troca-o-barra-c-do-cmd-por-c` fala do Studio porque o caso foi lá. A exceção é a linha da 4c
no roteiro, que a `validar-fase` marca.

## Fora de escopo

- **A migração** de um central antigo (o `jogos.md`, a `jogos/`, a chave `jogos_para_terceiros`):
  ninguém usa um central de verdade (decisão 17).
- **O Roblox no modo cópia** (o Codex): lá não há registro nem a pergunta. A cópia leva todas as
  lições do kit, e quem faz jogo nela segue a seção 2 do guia, como hoje (R3).
- **A forma das perguntas da `iniciar-sdd`**, que varia entre as conversas (decisão 16): é da fase 5.
  Esta fase só põe uma pergunta a mais, no mesmo formato das outras.
- **A escolha das lições que o kit entrega** (decisão 6): é da fase 7. Esta fase só separa as lições
  do Roblox das outras.
- **Fazer pelo usuário a seção 1 do guia** (o Studio): ela precisa das mãos dele no Studio.
- **Trocar a marca do Roblox por comando:** desmarcar é à mão, no `projetos.md`, como a de terceiros.
- **O roteiro (seção 7):** a `validar-fase` marca a fase, e o resto é da GER.

## Decisões

**Do autor do kit, já tomadas** (decisão 17, 2026-12-11, todas na opção recomendada):
- o lugar no roteiro: "A: fase 4c, antes da 5 (Recomendado)";
- o que muda de nome: "A: tudo, também no disco (Recomendado)";
- os centrais e registros que já existem: "A: ninguém usa; sem migração (Recomendado)";
- como se escolhe o extra: "A: pergunta ao registrar (Recomendado)";
- a fase 5: "A: espera a 4c (Recomendado)".

**Do autor do kit, pela EST, em 2026-12-11** (o cartão das duas perguntas desta spec):
- o que o "sim" faz: "A: prepara sozinho (Recomendado)". A skill faz sozinha a seção 2 do guia e
  aponta a seção 1 (R4). As opções descartadas eram B (só a marca, apontando o guia) e C (só a
  marca);
- o texto da pergunta: "A: esse texto (Recomendado)" (R3). A opção descartada era B (outro texto,
  ditado por ele).

As decisões do agente, abaixo, foram aprovadas pelo autor do kit com a spec ("Aprovo",
2026-12-11).

**Do agente, dentro destas:**
- **A marca na coluna `Roblox` do `projetos.md`**, ao lado da de terceiros, porque a decisão 17 diz
  "grava a marca no registro". Descartado: guardar a marca no `golem.toml` do projeto. Esse arquivo
  vai ao git do projeto, e o registro é o lugar das marcas por projeto (fase 4b, P1).
- **Só `sim` liga o extra** (sem diferenciar maiúsculas), ao contrário da marca de terceiros,
  porque aqui o erro de digitação não desprotege nada.
- **Só o registro de cinco colunas.** Sem migração, ler as tabelas de três e de quatro colunas é
  código sem caso: o `projetos.md` nasce nesta fase.
- **O Studio MCP fica nos arquivos do núcleo**, em partes com "Roblox" no título (o gancho, o
  revisor e o validador). **Isso se afasta da letra do roteiro**, que diz que "jogo", "place" e
  "Studio" "ficam só no extra Roblox" (`docs/plano-produto.md:627`). O roteiro deixa à spec "o que
  dele vai ao extra", e esta é a leitura dela: o extra são os arquivos que o projeto recebe
  (`templates/roblox/`, o guia, as lições), e as partes do Roblox nos scripts e nos agentes do kit
  ficam marcadas onde estão. Descartado: agentes `revisor-roblox` e `validador-roblox`, que o plugin
  mostraria a todo projeto e que repetiriam o resto dos agentes. Também descartado: um módulo do
  gancho só para o Roblox, que não tem falha vista que o peça. Num projeto sem Roblox, essas partes
  não fazem nada do Roblox: o matcher só casa com um servidor que tenha um `multi_edit` (R2).
- **As quatro lições do Roblox do kit ficam no kit e não vão a projeto do central**, nem com o
  extra, e vão na cópia, como hoje. A lista fica na `iniciar-sdd`, e o porquê está no R3.
  Descartado: copiá-las com o "sim", porque no plugin elas não chegam pelo gancho. Descartado: movê-las para `templates/roblox/licoes/`, porque aí o gancho do kit
  deixaria de entregá-las a quem mexe no `guia-roblox.md` e no `validador.md`. Também descartado: um
  campo novo no frontmatter, que mudaria a régua para um uso só.
- **Os nomes internos do código e dos testes passam a "projeto"**, menos os do Roblox. Descartado:
  mudar só o que aparece na tela, como na fase 4b com o `cliente`. Lá, a palavra "cliente" era só
  interna. Aqui, "projeto" é o conceito do núcleo, e o roteiro pede a troca no `golem.py`, na régua e
  no gancho.
- **Os ids das lições ficam**, e o texto das lições também, porque é registro. A exceção é a
  `o-claude-md-…`, que vai a todo projeto e fala "jogo" no sentido de projeto (R5).

## Contexto

- **A suíte em `b58e0bd`:** `253 passed in 97.86s (0:01:37)`, sem puladas, com o comando dos
  "Comandos reais", rodado nesta conversa. O `regua.py --conferir` deu
  `ok       .claude/indice/licoes.yaml`.
- **A busca do inventário**, rodada nesta conversa em `b58e0bd`:
  `git ls-files | grep -v '^specs/' | xargs grep -c -i -E '\bjogos?\b|\bplace\b|studio'`. Ela acha
  43 arquivos. Os que mais falam são o `test_golem.py` (101 linhas), o `test_gancho.py` (79), o
  `golem.py` (77), o `docs/plano-produto.md` (66), o `README.md` (53) e a `iniciar-sdd` (44).
- **O `templates/AGENTS.md`** já é geral (decisão 17), e a busca não acha nada nele nem no
  `docs/operacao-das-conversas.md`.
- **A suíte não lê o central da máquina** (`conftest.py:30-34`). A árvore `Plugin`
  (`conftest.py:182-222`) monta o kit, um projeto e o central, e os testes novos a reusam.

## Padrões a seguir

- **O `--roblox`** segue o `--terceiros`: o mesmo parser (`golem.py:836-842`), a mesma marca que não
  se desmarca e os mesmos testes (`test_golem.py`, o registro com `--terceiros`).
- **A pergunta do Roblox** segue as perguntas do passo 2 da `iniciar-sdd`: botões, ou texto numerado
  onde não houver botões.
- **A cópia do extra** segue o passo 4 da `iniciar-sdd`: `cp -n` e "só o que falta".

## Notas do usuário

- "nós estamos forçando demais no Roblox, mas esse era para ser um repositório com SDD útil para uso
  geral, para mim também, com algumas funcionalidades de Roblox para que alguns amigos meus pudessem
  utilizar para isso já. E já que eles não tinham muita instrução, precisava ser fácil para eles
  também." (o autor do kit, à EST, 2026-12-11; decisão 17)

## Perguntas em aberto

- ~~**O que o "sim" faz** (R4).~~ Respondida em 2026-12-11: "A: prepara sozinho (Recomendado)".
- ~~**O texto da pergunta** (R3).~~ Respondida em 2026-12-11: "A: esse texto (Recomendado)".
- ~~Os detalhes de implementação ("Decisões", "Do agente").~~ Aprovados com a spec, em 2026-12-11.
