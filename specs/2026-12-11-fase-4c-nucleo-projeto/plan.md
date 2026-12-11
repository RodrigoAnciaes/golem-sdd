# Fase 4c: o núcleo fala "projeto"; o Roblox é um extra — Plano

O fluxo é o da receita `completo` do kit (`AGENTS.md`, "Como o Golem trabalha aqui"):
- o revisor e o validador rodam a cada grupo, no Opus, com o modelo passado na chamada;
- não há parada entre os grupos;
- o guardião lê o diff inteiro do PR antes do PEDIDO de merge.

O G3 é só de documentação (as skills) e segue o caminho rápido da regra 11, só com o revisor. O G4
tem os manifestos e o `test_conciliar.py` e segue o caminho completo. Um commit por grupo, na branch
da fase, se o autor do kit o aprovar junto com a spec.

**Antes do G1:**
- a spec aprovada pelo autor do kit (as duas perguntas do cartão já têm resposta, no R3 e no R4);
- a branch trazida para a `main` do momento, se ela tiver andado, e as linhas citadas reconferidas.

Entre o G1 e o G3, a `iniciar-sdd` ainda busca a chave antiga (`jogos_para_terceiros`). A branch só
fica coerente no fim do G3, e é ela inteira que vai ao merge.

## G1 — O registro e o central (R1)

- [x] `.claude/golem.py`:
  - `REGISTRO = "projetos.md"`, a pasta `projetos/` no `criar_central`, o título e o comentário do
    cabeçalho;
  - o cabeçalho de cinco colunas, com `Roblox`. O `_linha_do_registro` lê só as linhas de cinco
    células, e saem os `_CABECALHOS` de três e quatro e a passagem a quatro colunas do
    `_registro_com`. Na coluna `Roblox`, só `sim` vale `sim`;
  - o `registrar --roblox`, que marca e, rodado de novo sem ele, não desmarca;
  - a chave `projetos_para_terceiros` em `VALORES` e `FORA_DAS_RECEITAS`, com a mensagem de erro
    da linha fora do central;
  - o `onde`, com a linha `roblox`;
  - a mensagem do `game.…` no `_cita_o_projeto`: "cita um script do place do Roblox";
  - as mensagens, o `USO`, as docstrings, os comentários e os nomes internos passam a "projeto".
- [x] `.claude/tests/conftest.py`: o `plugin.jogo` passa a `plugin.projeto`, e a docstring da
  árvore `Plugin` muda junto.
- [x] `.claude/tests/test_golem.py`, `test_regua.py`, `test_gancho.py` e `test_plugin.py`: os
  nomes no disco (`projetos.md`, `projetos/`, `projetos_para_terceiros`), o cabeçalho, as mensagens
  que eles conferem, os nomes dos testes e o fixture. Os testes do Studio MCP ficam.
- [x] Testes novos e trocados no `test_golem.py`:
  - o `central` cria o `projetos.md`, com o cabeçalho de cinco colunas, e a `projetos/`, e não cria
    nem o `jogos.md` nem a `jogos/`;
  - o `registrar --roblox` marca `sim` na coluna `Roblox`. Rodado de novo sem ele, a marca fica, e a
    linha não se duplica. `--roblox` e `--terceiros` juntos marcam os dois;
  - à mão, na coluna `Roblox`, `Sim` vale `sim`, e um valor que não é `sim` vale `não`;
  - o `onde` diz `roblox: sim`, `roblox: não` e "fora do registro";
  - a chave `jogos_para_terceiros` no `golem.toml` do central é desconhecida: sai o erro da chave,
    como o de qualquer chave que o kit não conhece (`golem.py:163-165`). É a prova do "sem
    migração";
  - sai o teste do registro antigo de três colunas, porque ele cobria a leitura que este grupo tira.

## G2 — O gancho e a régua (R2)

- [x] `.claude/hooks/licoes_relevantes.py`: o título do bloco do acervo geral ("valem para todo
  projeto"), a docstring dos dois acervos e os comentários. As partes do Studio MCP ficam, com o
  comentário dizendo que são do extra Roblox.
- [x] `.claude/regua.py`: a docstring e as mensagens do aviso de divergência ("a lição deste projeto
  mudou", "subida de novo por outro projeto"). O comentário do `game.…` diz que ele é do Roblox.
- [x] Os testes que conferem essas mensagens (`test_gancho.py`, o bloco do acervo geral;
  `test_regua.py`, o `DIVERGIU` e as frases do aviso).

## G3 — As skills (R3, R4, R5)

- [x] `.claude/skills/iniciar-sdd/SKILL.md`:
  - o texto em "projeto", com o gatilho "registrar um jogo" mantido na descrição;
  - a pergunta do Roblox no passo 2, com o texto do R3;
  - o `--roblox` no passo de registrar (o 6, depois da renumeração);
  - o passo 4 sem as quatro lições do Roblox (nem com o "sim"), e o passo da cópia (o 9, depois da
    renumeração) dizendo que copia todas;
  - na conferência de um projeto já registrado com a marca `não`, a pergunta do Roblox de novo;
  - o passo novo do extra, com os cinco passos do R4;
  - o caminho sem Python, com cinco células;
  - a chave `projetos_para_terceiros` na busca e na escrita.
- [x] A lição da premissa refutada na spec, pela skill `licao` (regra 7): a lição com gatilho nunca
  entra pela área, e por isso uma lição cujos gatilhos só casam com arquivos do kit não chega ao
  projeto do central. Escrita sem "jogo", "place" nem "Studio", para não cair no critério do
  vocabulário: os arquivos do kit se citam pelo caminho. O índice se regera pela régua.
- [x] `.claude/skills/licao/SKILL.md`, `configurar`, `diagnostico`, `sessao-gerente`,
  `iniciar-conversa`, `implementar-fase`, `validar-fase` e `constituicao`: o que o R5 diz de cada
  uma.

## G4 — Os agentes, os documentos e os manifestos (R4, R5)

- [x] `.claude/agents/revisor.md` e `validador.md`: as seções do place passam a começar por "Só num
  projeto do Roblox". O `tools:` não muda.
- [x] `README.md`, `WORKFLOW.md`, `docs/guia-configuracao.md`, `docs/licoes/README.md` e
  `templates/fase/validation.md`: o que o R5 diz de cada um.
- [x] `docs/guia-roblox.md`: a seção 2 (R4) e o "registrar um jogo".
- [x] `docs/licoes/o-claude-md-da-pasta-de-cima-nao-chegou-ao-jogo.md`: o texto em "projeto", com
  a nota da pasta da época (R5). O id fica, e a régua regera o índice se o gatilho mudar.
- [x] `.claude-plugin/plugin.json`, `marketplace.json`, `AGENTS.md` e o par dele no
  `test_conciliar.py`, além dos motivos `:127` e `:130` e da docstring do `test_credito.py:6`.
- [x] **Quem muda, varre**, com a busca do `validation.md`. O que ela achar fora da lista permitida
  entra neste grupo.

## G5 — A verificação e o registro

- [x] Os comandos do `validation.md`, com a saída colada.
- [x] As verificações manuais M1 e M2 (o `golem.py` numa árvore descartável, sem login) e a rodada
  L1 pelo `claude -p`, com o token de teste.
- [x] O `validation.md` com a contagem final e os itens marcados.
- [ ] O guardião sobre o diff inteiro, e as correções dele.

## Alterações de escopo durante a fase

| Data | O quê | Por quê | Quem aprovou |
|---|---|---|---|
