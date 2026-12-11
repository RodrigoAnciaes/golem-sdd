# Fase 4c: o núcleo fala "projeto"; o Roblox é um extra — Validação

O contrato de merge da fase. Os comandos rodam da raiz do worktree, no Git Bash.

- `PY` é um Python 3.8+ com pytest. Nesta máquina, é o do `.venv` de outro projeto
  (`agent_validation_env`).
- `PYR` é o Python do instalador oficial, sem pytest, que roda a régua, o `golem.py` e o gancho.
- `TMP` é uma pasta descartável no scratchpad da conversa. As verificações manuais rodam numa cópia
  do kit feita ali com `git archive HEAD`, com um central e os projetos de teste ali dentro. Elas
  nunca mexem no worktree nem no `~/Golem` da máquina: o `GOLEM_CENTRAL` aponta para `$TMP/Golem`.
- `BASE` é a base comum com a `main`: `git merge-base origin/main HEAD` (`b58e0bd` no corte da
  branch).

## Verificações automatizadas

- [x] `"$PY" -m pytest .claude/tests -o addopts= -q -p no:cacheprovider -rs` → `N passed`, sem
  falhas nem puladas. **N** é 253 (a contagem em `b58e0bd`), mais os testes novos e menos os que
  saem, anotados aqui ao fim de cada grupo. Se a `main` andar, a contagem dela entra no lugar do 253.
  - G1: sai 1 (o registro de três colunas), entram 10 (o `--roblox`, os seis valores da coluna
    `Roblox`, a linha de quatro colunas e a chave antiga) → **262**.
  - G2: nenhum teste novo (só conferências a mais nos que existem) → **262**.
  - G3: só documentação (as skills e uma lição) → **262**.
  - G4: nenhum teste novo (o `test_conciliar.py` e o `test_credito.py` só mudam o texto) → **262**.
- [x] `"$PYR" .claude/regua.py --conferir` → termina com `ok       .claude/indice/licoes.yaml`, sai
  0, sem nenhuma linha `AVISO`.
- [x] **O vocabulário do núcleo** (R5):

  ```bash
  git grep -n -i -E '\bjogos?\b|\bplace\b|\bstudio\b' -- . ':!specs' ':!docs/plano-produto.md' \
    ':!templates/roblox' ':!docs/guia-roblox.md' ':!docs/licoes/o-studio-*' \
    ':!docs/licoes/o-agente-cria-script-pelo-execute-luau-sem-caminho.md' \
    ':!docs/licoes/proibir-pelo-efeito-deixa-a-brecha-do-que-nao-tem-o-efeito.md' \
    ':!.claude/indice/licoes.yaml'
  ```

  Em `b58e0bd`, a busca dá 489 linhas. **Esperado:** cada linha que sobra cai num destes casos, e
  a lista vai colada aqui, agrupada por arquivo, com o caso de cada grupo:
  1. uma parte que só vale no Roblox, com "Roblox" no título da seção, no comentário ou na mesma
     linha: as seções do place no revisor e no validador, o Studio MCP no gancho e nos testes dele,
     o `game.…` da régua e do `golem.py`, o exemplo do DataStore na `licao`, a pergunta e o passo do
     extra na `iniciar-sdd`, as linhas do Roblox no `README.md` e no `templates/fase/validation.md`;
  2. o id `o-claude-md-da-pasta-de-cima-nao-chegou-ao-jogo`, onde ele é citado, e a nota da pasta
     da época dentro dela ("`~/Golem/jogos/` (a pasta que hoje é `projetos/`)");
  3. o gatilho "registrar um jogo" na descrição da `iniciar-sdd`;
  4. os testes do G1 que provam o "sem migração", porque eles citam o nome antigo para conferir que
     ele não existe: o `central` sem `jogos.md` nem `jogos/`, e a chave `jogos_para_terceiros`
     desconhecida;
  5. a lição `o-git-bash-troca-o-barra-c-do-cmd-por-c`, geral, cujo caso foi o Studio (o registro
     fica, R5).

  O revisor do G4 lê a lista contra estes cinco casos.
- [x] **Os nomes internos** (R1), que o `\b` da busca acima não acha, porque o `_` conta como letra:
  `git grep -n -i -E '_jogos?|jogos?_' -- .claude`. Em `b58e0bd`, dá 80 linhas. **Esperado:** só as
  dos testes do caso 4 acima, e as do Studio MCP (caso 1), se houver.
- [x] `git grep -n -E 'jogos\.md|jogos_para_terceiros|"jogos"|jogos/' -- .claude ':!.claude/tests' ':!.claude/indice' README.md WORKFLOW.md docs/guia-configuracao.md docs/licoes/README.md`
  → vazio: nada do núcleo fala mais do registro, da pasta ou da chave antigos. Nos testes, o
  critério acima (caso 4) cobre. O índice fica fora porque copia o `gatilho:` da `o-claude-md-…`,
  com a pasta da época (caso 2).
- [x] `git diff "$BASE"..HEAD --stat -- templates/roblox docs/licoes/o-studio-* docs/licoes/o-agente-cria-script-pelo-execute-luau-sem-caminho.md docs/licoes/proibir-pelo-efeito-deixa-a-brecha-do-que-nao-tem-o-efeito.md docs/licoes/o-git-bash-troca-o-barra-c-do-cmd-por-c.md`
  → vazio: o extra e as lições do Roblox não mudam.
- [x] `wc -w AGENTS.md templates/AGENTS.md` → os dois abaixo de 3.000.
- [x] `git diff "$BASE"..HEAD --name-only -- .agents .codex` → vazio: as cópias do Codex não se
  versionam no kit.

## Verificações manuais

**M1 e M2**: executa o agente, pelo Git Bash, com a saída colada aqui. **A árvore:**
1. `git archive HEAD | tar -x -C "$TMP/kit"`;
2. `export GOLEM_CENTRAL="$TMP/Golem"` e `"$PYR" "$TMP/kit/.claude/golem.py" central`;
3. dois projetos com `git init`: `$TMP/geral` e `$TMP/obby`.

1. **O central e o registro (R1).**
   1. `ls "$TMP/Golem"` → **deve sair** `golem.toml`, `projetos.md` e `projetos/`, sem `jogos.md`
      nem `jogos/`.
   2. `"$PYR" "$TMP/kit/.claude/golem.py" registrar "$TMP/geral" --nome geral`, e o mesmo para o
      `obby`, com `--roblox`. `cat "$TMP/Golem/projetos.md"` → **deve sair** o cabeçalho
      `| Projeto | Pasta | Registrado em | Para terceiros | Roblox |`, a linha do `geral` com `não` e
      `não`, e a do `obby` com `não` e `sim`.
   3. O `registrar` do `obby` de novo, sem `--roblox` → a linha fica igual, com `sim`, e não se
      duplica.
   4. Com a pasta corrente em cada projeto, `"$PYR" "$TMP/kit/.claude/golem.py" onde` → **deve
      dizer** `roblox: não` no `geral` e `roblox: sim` no `obby`.
2. **Sem migração (R1).** Acrescente `jogos_para_terceiros = "nao"` ao `$TMP/Golem/golem.toml` e
   rode o `onde` no `geral` → **deve sair** o `ERRO` da chave `jogos_para_terceiros`, que não
   existe, com as chaves que valem, e entre elas a `projetos_para_terceiros`.

**L1, a `iniciar-sdd` de ponta a ponta (R3, R4).** Executa o agente, pelo `claude -p`. O plugin é
instalado do worktree, numa configuração isolada, com o login pelo token de
`~/.golem/token-claude`, como na `validar-fase`. O `-p` não abre a ferramenta de pergunta, então as
respostas vão em texto, e os botões não se provam aqui.

São duas rodadas. Cada uma tem um central novo e uma conversa só, retomada com `--resume`, e faz os
dois itens abaixo, nessa ordem. À pergunta de terceiros, que vem no primeiro registro de um central
novo, a resposta é "Não, só para mim", e à do `git init` da pasta nova, "sim". A prova é a transcrição mais o disco. A contagem das lições
parte de **K**, as lições de `docs/licoes/` do kit no head da fase, fora o `README.md`: 16 em
`b58e0bd`, mais a lição nova do G3, 17.

1. Peça "registrar um projeto" e dê o nome `notas`, sem pasta. Ao Roblox, responda "não".
   **Deve sair**, no disco:
   - `$GOLEM_CENTRAL/projetos/notas/` com o `AGENTS.md` do modelo (o bloco "Comandos reais" com as
     lacunas);
   - sem `docs/regras-de-area.md` nem `specs/tech-stack.md`;
   - em `docs/licoes/`, as K − 4 lições do kit (sem as quatro do Roblox do R3), nenhuma de
     `templates/roblox/licoes/`, e o índice com `total:` K − 4 (13, com K = 17);
   - no `projetos.md`, a linha `notas` com `não` na coluna `Roblox`.

   Na transcrição, **deve aparecer** a pergunta do Roblox, feita antes de gravar o registro.
2. Na mesma conversa, peça "registrar um jogo" e dê o nome `obby`, sem pasta. Ao Roblox, responda
   "sim". **Deve sair**, no disco:
   - em `$GOLEM_CENTRAL/projetos/obby/`, o bloco "Comandos reais" do `AGENTS.md` igual ao
     `templates/roblox/comandos-reais.md`;
   - o `specs/tech-stack.md` igual ao `templates/roblox/tech-stack.md`;
   - o `docs/regras-de-area.md` igual ao `templates/roblox/regras-de-area.md`;
   - em `docs/licoes/`, as mesmas K − 4 lições do kit e as duas de `templates/roblox/licoes/`, e o
     índice com `total:` K − 2 (15, com K = 17);
   - no `projetos.md`, `sim` na coluna `Roblox`.

   No fecho, **deve aparecer** a seção 1 do `docs/guia-roblox.md` (o Studio) e o caminho do
   `Executor.luau`.

**Pelo usuário:** nada. Os botões da pergunta nova seguem a forma das outras perguntas do passo 2,
que é da fase 5 (decisão 16).

## Casos de borda

- [x] O `--roblox` e o `--terceiros` juntos: a linha leva `sim` nas duas colunas (teste do G1).
- [x] Um valor escrito à mão na coluna `Roblox`: `Sim` vale `sim`, e um valor que não é `sim`
  (`talvez`, vazio) vale `não` (teste do G1).
- [x] O `registrar` de novo sem o `--roblox`: a marca fica (teste do G1 e M1.3).
- [x] A chave antiga `jogos_para_terceiros` no central: erro de chave desconhecida (teste do G1 e
  M2).
- [x] O projeto já registrado, com o pedido de "conferir o que falta": a marca da coluna `Roblox`
  decide se o extra entra, e com a marca `não` a skill pergunta de novo pelo Roblox. A prova é a leitura do revisor do G3, porque a L1 não cobre esse caso.
- [x] O `AGENTS.md` que já existe, com o bloco "Comandos reais" preenchido: a skill não o troca sem
  mostrar a diferença e perguntar. A prova também é a leitura do revisor do G3.
- [x] O modo cópia (o passo 9 da `iniciar-sdd`, depois da renumeração do G3) copia todas as lições
  do kit, como hoje: leitura do revisor do G3.

## Requisitos da constituição

- [x] Nenhuma dependência nova: só a biblioteca padrão no Python e `sh` POSIX no gancho.
  `git diff "$BASE"..HEAD -- .claude/ | grep '^+import\|^+from'` mostra só módulos da biblioteca
  padrão, ou nada.
- [x] Nenhum nome de cliente, de outro projeto ou de pessoa além do autor do kit, fora do crédito.
  Os exemplos usam nomes genéricos (`notas`, `obby`, `geral`).
- [x] Revisor e validador por grupo, no Opus (o G3 só com o revisor, pelo caminho rápido), e o
  guardião sobre o diff inteiro antes do PEDIDO.

## Registro

- [x] O `CHANGELOG.md` do kit, se a `validar-fase` o pedir. O kit não tem um na raiz, como nas
  fases 4 e 4b.
- [x] A linha da 4c na seção 7 (`docs/plano-produto.md:627`), marcada pela `validar-fase`. O resto
  do roteiro é da GER.
- [x] As perguntas em aberto do `requirements.md` respondidas, com as palavras do autor do kit e a
  data.

## Resultado (2026-12-11)

Rodado pela conversa da fase, no worktree, com o Git Bash. O head da prova final é o do PEDIDO; a
suíte e a régua rodaram de novo nele (ver o PR).

**Automatizadas:**
- A suíte, a cada grupo e no head do G4 (`7a71097`): `262 passed in 95.74s (0:01:35)`, sem falhas
  nem puladas. A conta: 253 − 1 + 10 = 262 (as linhas por grupo, acima).
- A régua: `  ok       .claude/indice/licoes.yaml`, saída 0, sem `AVISO`.
- O vocabulário: 82 linhas (eram 489 em `b58e0bd`), todas nos cinco casos. Por arquivo:
  - caso 1 (o Roblox): `revisor.md` (4) e `validador.md` (14), nas seções do place que começam por
    "Só num projeto do Roblox", e a `:16` e a `:99` do validador, que dizem "place do Roblox";
    `golem.py` (6), `licoes_relevantes.py` (4), `regua.py` (2); as skills `constituicao` (1),
    `iniciar-sdd` (12, a pergunta, o passo 5, os ids das lições do Studio sob o comentário das
    quatro do Roblox, o fecho e a cópia), `licao` (5) e `validar-fase` (1); os testes do Studio MCP
    em `test_gancho.py` (6), `test_golem.py:140` e `:687`, `test_regua.py:307`; o `README.md` (12),
    o `WORKFLOW.md` (2) e o `templates/fase/validation.md` (1);
  - caso 2: o `README.md:366` (o id) e a lição `o-claude-md-…` (3: o id e a nota da pasta);
  - caso 3: o gatilho "registrar um jogo" na descrição da `iniciar-sdd` (1);
  - caso 4: `test_golem.py:354` (o `central` sem `jogos.md` nem `jogos/`);
  - caso 5: a lição `o-git-bash-troca-o-barra-c-do-cmd-por-c` (3).
- Os nomes internos: 3 linhas, todas `test_golem.py:575-579` (o teste da chave antiga, caso 4); eram
  80.
- Os nomes antigos fora dos testes e do índice: vazio.
- O extra e as lições do Roblox e do git-bash: `git diff b58e0bd..HEAD --stat` vazio.
- `wc -w`: `2580 AGENTS.md` e `2521 templates/AGENTS.md`.
- `.agents` e `.codex`: fora do diff.

**M1 e M2** (numa cópia do head `7a71097` pelo `git archive`, com o `GOLEM_CENTRAL` numa pasta
temporária):
- M1.1: `ls` do central → `golem.toml`, `projetos`, `projetos.md`.
- M1.2: o `projetos.md` com o cabeçalho de cinco colunas, `| geral | … | 2026-12-11 | não | não |` e
  `| obby | … | 2026-12-11 | não | sim |`.
- M1.3: o `registrar` do `obby` sem `--roblox` → `nada mudou`, uma linha só do `obby`.
- M1.4: `roblox: não` no `geral`; `roblox: sim (um jogo do Roblox: o extra Roblox)` no `obby`.
- M2: `ERRO … golem.toml:3: a chave `jogos_para_terceiros` não existe. As que valem: […],
  projetos_para_terceiros`, saída 1.

**L1: passou nas duas rodadas.** Executou a conversa da fase, pelo `claude -p` (Claude Code 2.1.345,
`--model opus`), com o plugin instalado de uma cópia do head `7a71097`, a configuração isolada, o
login pelo token de teste e um central novo por rodada; uma conversa por rodada, retomada com
`--resume`. As respostas foram em texto: os botões não se provam aqui.
- **`notas` ("registrar um projeto", "não"):** a primeira resposta da skill trouxe a pergunta "Este
  projeto é um jogo do Roblox?", com as duas opções do R3, junto da de terceiros e da do `git init`;
  o `registrar` só rodou depois da resposta, sem `--roblox` (conferido na transcrição das duas
  rodadas). No disco, nas duas: 13 lições (nenhuma das quatro do Roblox do kit, nenhuma de
  `templates/roblox/licoes/`), `total: 13`, sem `docs/regras-de-area.md` nem `specs/tech-stack.md`,
  o bloco "Comandos reais" igual ao do modelo, e a linha `| notas | … | não | não |`.
- **`obby` ("registrar um jogo", "sim"):** a pergunta do Roblox veio de novo, e a de terceiros não
  (a linha `projetos_para_terceiros = "nao"` já estava gravada). No disco, nas duas: o bloco
  "Comandos reais" igual ao `templates/roblox/comandos-reais.md`, o `specs/tech-stack.md` e o
  `docs/regras-de-area.md` iguais aos modelos, 15 lições (as 13 e as duas do Roblox), `total: 15`, o
  `docs/regras-de-area.md` no `git add`, e a linha `| obby | … | não | sim |`. O fecho apontou a
  seção 1 do `docs/guia-roblox.md` e o caminho do `Executor.luau`, por extenso, nas duas.
- Visto, fora dos critérios: na rodada 1, o `registrar --roblox` rodou duas vezes; a segunda não
  mudou nada, e a linha não se duplicou.

**Casos de borda:** os quatro primeiros, pelos testes do G1 (rodados pelo validador do G1, com
mutação) e pelo M1/M2. Os três últimos, pela leitura do revisor do G3 (2026-12-11): a conferência
com a marca `não` repete a pergunta 3 (`iniciar-sdd`, passo 2); o bloco preenchido sai como
"diferente do modelo; mostre a diferença e pergunte", e o já trocado como "já é o do Roblox" (os
três ramos testados numa pasta descartável); a cópia (passo 9) copia todas as lições.

**Constituição:** o `git diff b58e0bd..HEAD -- .claude/ | grep '^+import\|^+from'` sai vazio; o
diff não acrescenta nome de pessoa fora do crédito. Revisor e validador por grupo, no Opus: G1 sem
bloqueio e valida; G2 com bloqueio, corrigido, sem bloqueio e valida; G3 (caminho rápido) com
bloqueio, corrigido, sem bloqueio; G4 sem bloqueio e valida. O guardião, sobre o diff inteiro do PR: com bloqueio (a `licao`
dava a armadilha do `DataStore` por geral), corrigido, e sem bloqueio depois da contagem
atualizada.

**Registro:** o kit não tem `CHANGELOG.md` na raiz. A linha da 4c no roteiro está marcada. As
perguntas em aberto do `requirements.md` estão respondidas, com as palavras e a data.

## Não exigido nesta fase

- A migração de um central antigo.
- O Roblox no modo cópia (o Codex).
- A forma das perguntas da `iniciar-sdd` e os botões delas (fase 5).
- A escolha das lições que o kit entrega (fase 7).
- Mudar o texto das `specs/` antigas e do `docs/plano-produto.md`, fora a linha da 4c.
- Os ids das lições.
