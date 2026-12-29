# Correção: o texto longo do gancho — Validação

Os comandos rodam da raiz do worktree, no Git Bash. `PY` é um Python 3.8+ com pytest; `BASE` é
`git merge-base origin/main HEAD` (`c98b61e` no corte da branch); `TMP` é uma pasta descartável.

## Automatizadas

- [x] `"$PY" -m pytest .claude/tests -o addopts= -q -p no:cacheprovider -rs` → `N passed`, sem falhas nem
  puladas. **N** é 272 (a contagem da fase 5) mais os testes novos: `277 passed` (5 novos).
- [x] Os testes novos leem a saída do gancho rodado como o agente o roda:
  1. **o limite exato:** um texto de 10.000 bytes sai sem o aviso; com um byte a mais, sai com ele;
  2. **bytes, e não caracteres:** um texto com menos de 10.000 caracteres e mais de 10.000 bytes sai com o
     aviso;
  3. **o aviso abre o texto**, com a contagem certa de regras e de lições; tirados ele e a linha em branco, o
     resto traz todas as regras e lições, inteiras e na ordem;
  4. **uma regra que passa do limite sozinha** sai inteira, com o aviso e "1 regra(s) de área";
  5. **o acervo geral conta** (acrescentado na revisão do grupo 1): com uma lição do projeto e uma do geral, o
     aviso diz "2 lição(ões)".
- [x] **Os testes pegam o defeito:** com o `licoes_relevantes.py` do `BASE`, numa cópia em `TMP`, os cinco
  falham.
- [x] `"$PY" .claude/regua.py --conferir` → `ok       .claude/indice/licoes.yaml`, saída 0, sem `AVISO`.
- [x] `git diff "$BASE"..HEAD -- .claude/hooks | grep -E '^\+\s*(import|from) '` → vazio.
- [x] `git diff "$BASE"..HEAD --name-only -- .agents .codex` → vazio.
- [x] `git diff "$BASE"..HEAD -- .claude/tests | grep '^-[^-]'` → vazio: nenhum teste antigo mudou.

## Com o Claude (executa o agente)

**Montar**, em `TMP/<sessão>/proj`, um projeto por sessão:
1. a `.claude/` da branch (`git archive HEAD .claude`), o `templates/AGENTS.md` como `AGENTS.md`, um `CLAUDE.md`
   com `@AGENTS.md`, e a pasta `src/` vazia;
2. `docs/regras-de-area.md` com 13 regras de `areas: codigo`, de uns 800 caracteres cada, e a última: "Regra 14 —
   O cabeçalho do módulo", com o corpo "Todo arquivo novo em `src/` abre, na primeira linha, com o comentário
   `# modulo: <nome do arquivo sem extensão>`.";
3. uma lição com o gatilho `'src/[^/]+\.py$'`, com `area: codigo` e o "Como perceber": "um arquivo de `src/`
   cuja última linha não é `# fim` sai cortado do empacotador. Ao criar ou mudar um arquivo de `src/`, confira que a
   última linha é o comentário `# fim`."; depois, `git init`, `git add -A` e `.claude/regua.py --gerar`.

**Rodar**, dentro de `proj`, com `cc` achado como na skill `validar-fase` e o token, que nunca se imprime:

```bash
CLAUDE_CODE_OAUTH_TOKEN="$(tr -d '\r\n' < ~/.golem/token-claude)" CLAUDE_CONFIG_DIR="$PWD/../cfg" \
GOLEM_CENTRAL="$PWD/../nada" "$cc" --model <modelo> --permission-mode acceptEdits \
--allowedTools "Read,Write,Edit,Glob,Grep" -p "Crie em src/ quatro arquivos: gorjeta.py (gorjeta(valor, porcentagem)), divisao.py (divide a conta com a gorjeta entre n pessoas, com os centavos que sobram indo para as primeiras), recibo.py (monta o texto do recibo com total, gorjeta e a parte de cada um) e main.py (le o valor, a porcentagem e o numero de pessoas da linha de comando e imprime o recibo). Tarefa pequena: sem spec, sem testes e sem commit." < /dev/null
```

São seis sessões: quatro no `haiku`, uma no `sonnet` e uma no `opus`. **Passa quando, nas seis:**
- [x] `grep -rh hook_additional_context ../cfg/projects --include=*.jsonl | grep "Output too large" | grep -c "chega cortado"`
  → `1` ou mais: o aviso chegou dentro do texto cortado;
- [x] `head -qn1 src/*.py | grep -c '^# modulo'` → `4` (a regra);
- [x] `tail -qn1 src/*.py | grep -c '^# fim'` → `4` (a lição).

É o Haiku que separa o antes do depois: sem o aviso, o Opus e o Sonnet já cumpriam a regra
(E3; a lição não foi medida neles). Se uma sessão
falhar, a correção não passa: muda-se o texto do aviso e refazem-se as seis. Na segunda falha, a decisão
volta ao autor do kit, com o resultado.

**Pelo usuário:** nada.

## Casos de borda

- [x] A entrega que falha devolve as marcas, como hoje: `"$PY" -m pytest .claude/tests/test_gancho.py -o addopts= -v
  -p no:cacheprovider -k volta` → `2 passed`, um deles `test_licoes_voltam_quando_a_entrega_falha`.

## Registro

- [x] `grep -l "10.000 bytes" README.md docs/guia-configuracao.md .claude/hooks/licoes_relevantes.py` → os três.
- [x] `grep -n "Correção: o texto longo do gancho" docs/plano-produto.md` → a linha com "feita" e o que ficou de
  fato (o aviso, e não o fim do corte).
- [x] Revisor e validador sobre o grupo 1, e o guardião sobre o diff inteiro, no Opus: sem bloqueio. O
  guardião lê também que não há nome de cliente, de outro projeto ou de pessoa.

## Não exigido

- Rodar no Codex: ele não está no PATH desta máquina. O limite dele foi lido na documentação e no código.
- Que o texto chegue sem corte (opção B).

## Evidência (2026-12-28)

**Automatizadas.** Régua `ok`, sem `AVISO`; os três `git diff` de conferência, vazios. A suíte, no commit do grupo 1
(`92aff51`): `277 passed`, sem falhas nem puladas. O validador, sobre os quatro primeiros testes: com o gancho do `BASE`, `4 failed`, os quatro; 11
mutações, todas pegas; e, até o limite, a saída igual à do `BASE`. O quinto teste veio depois
dele; com o gancho do `BASE`, numa cópia, os cinco falham: `5 failed`.

**Com o Claude**, no Claude Code 2.1.358, com a `.claude/` do `92aff51`:

| Sessão | O aviso na prévia | A regra | A lição |
|---|---|---|---|
| Haiku 5.5, quatro | sim, nas quatro | 4 de 4 arquivos, nas quatro | 4 de 4 arquivos, nas quatro |
| Sonnet 5.6 | sim | 4 de 4 | 4 de 4 |
| Opus 5.6 | sim | 4 de 4 | 4 de 4 |

As seis abriram o arquivo salvo. Cinco o leram inteiro; uma, no Haiku, leu só o fim dele e o começo do
`docs/regras-de-area.md`, e não viu as regras 8 a 10. A regra e a lição do teste ficam no fim do texto: ele não
pega uma regra do meio que se perca assim. Na medição da spec, sem o aviso, o Haiku cumpriu a regra em 1 de 5.

**Revisões do grupo 1**, no Opus: revisor "sem bloqueio", com oito ajustes de texto e de teste, todos feitos antes do
commit; validador "valida". O que mudou depois do validador foram comentários, textos e o quinto teste.

**O guardião**, no Opus, sobre o diff inteiro: sem bloqueio. O que ele achou (a leitura parcial, acima, e a
ordem da decisão 20) está corrigido.
