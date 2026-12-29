# Correção: o texto longo do gancho — Validação

Os comandos rodam da raiz do worktree, no Git Bash. `PY` é um Python 3.8+ com pytest; `BASE` é
`git merge-base origin/main HEAD` (`c98b61e` no corte da branch); `TMP` é uma pasta descartável.

## Automatizadas

- [ ] `"$PY" -m pytest .claude/tests -o addopts= -q -p no:cacheprovider -rs` → `N passed`, sem falhas nem
  puladas. **N** é 272 (a contagem da fase 5) mais os testes novos, anotados aqui.
- [ ] Os testes novos leem a saída do gancho rodado como o agente o roda:
  1. **o limite exato:** um texto de 10.000 bytes sai sem o aviso; com um byte a mais, sai com ele;
  2. **bytes, e não caracteres:** um texto com menos de 10.000 caracteres e mais de 10.000 bytes sai com o
     aviso;
  3. **o aviso abre o texto**, com a contagem certa de regras e de lições; tirados ele e a linha em branco, o
     resto traz todas as regras e lições, inteiras e na ordem;
  4. **uma regra que passa do limite sozinha** sai inteira, com o aviso e "1 regra(s) de área".
- [ ] **Os testes pegam o defeito:** com o `licoes_relevantes.py` do `BASE`, numa cópia em `TMP`, os quatro
  falham.
- [ ] `"$PY" .claude/regua.py --conferir` → `ok       .claude/indice/licoes.yaml`, saída 0, sem `AVISO`.
- [ ] `git diff "$BASE"..HEAD -- .claude/hooks | grep -E '^\+\s*(import|from) '` → vazio.
- [ ] `git diff "$BASE"..HEAD --name-only -- .agents .codex` → vazio.
- [ ] `git diff "$BASE"..HEAD -- .claude/tests | grep '^-[^-]'` → vazio: nenhum teste antigo mudou.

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
- [ ] `grep -rh hook_additional_context ../cfg/projects --include=*.jsonl | grep "Output too large" | grep -c "chega cortado"`
  → `1` ou mais: o aviso chegou dentro do texto cortado;
- [ ] `head -qn1 src/*.py | grep -c '^# modulo'` → `4` (a regra);
- [ ] `tail -qn1 src/*.py | grep -c '^# fim'` → `4` (a lição).

É o Haiku que separa o antes do depois: sem o aviso, o Opus e o Sonnet já cumpriam a regra
(E3; a lição não foi medida neles). Se uma sessão
falhar, a correção não passa: muda-se o texto do aviso e refazem-se as seis. Na segunda falha, a decisão
volta ao autor do kit, com o resultado.

**Pelo usuário:** nada.

## Casos de borda

- [ ] A entrega que falha devolve as marcas, como hoje: `"$PY" -m pytest .claude/tests/test_gancho.py -o addopts= -v
  -p no:cacheprovider -k volta` → `2 passed`, um deles `test_licoes_voltam_quando_a_entrega_falha`.

## Registro

- [ ] `grep -l "10.000 bytes" README.md docs/guia-configuracao.md .claude/hooks/licoes_relevantes.py` → os três.
- [ ] `grep -n "Correção: o texto longo do gancho" docs/plano-produto.md` → a linha com "feita" e o que ficou de
  fato (o aviso, e não o fim do corte).
- [ ] Revisor e validador sobre o grupo 1, e o guardião sobre o diff inteiro, no Opus: sem bloqueio. O
  guardião lê também que não há nome de cliente, de outro projeto ou de pessoa.

## Não exigido

- Rodar no Codex: ele não está no PATH desta máquina. O limite dele foi lido na documentação e no código.
- Que o texto chegue sem corte (opção B).
