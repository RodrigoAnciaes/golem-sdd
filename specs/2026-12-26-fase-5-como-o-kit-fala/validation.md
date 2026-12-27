# Fase 5: como o kit fala com o usuário — Validação

O contrato de merge da fase. Os comandos rodam da raiz do worktree, no Git Bash.

- `PY` é um Python 3.8+ com pytest; nesta máquina, o do `.venv` de outro projeto.
- `BASE` é `git merge-base origin/main HEAD` (`a27cdc0` no corte da branch).
- `TMP` é uma pasta descartável, fora do repositório, com uma cópia do head da fase (`git archive HEAD`).
  O `GOLEM_CENTRAL` aponta para dentro dela: nada toca o `~/Golem` da máquina.

## Verificações automatizadas

- [x] `"$PY" -m pytest .claude/tests -o addopts= -q -p no:cacheprovider -rs` → `N passed`, sem falhas nem
  puladas. **N** é 262 (a contagem em `a27cdc0`) mais os testes novos, anotados aqui ao fim de cada grupo.
  Fim do G1: `270 passed` (8 novos). Fim do G2: `272 passed` (2 novos). Fim do G3, do G4 e do G5: `272 passed`.
- [x] `"$PY" .claude/regua.py --conferir` → termina com `ok       .claude/indice/licoes.yaml`, sai 0, sem
  `AVISO`.
- [x] **O bloco de quem não respondeu não muda (R1):** `git diff "$BASE"..HEAD -- AGENTS.md templates/AGENTS.md`
  → só a convenção nova; nenhuma linha entre `<!-- golem:inicio -->` e `<!-- golem:fim -->`.
- [x] **A etapa (R4):** `for n in 0 1 2 3 4 5 6; do awk "/^## $n\\./{d=1; print; next} /^## /{d=0} d" WORKFLOW.md | grep -c "^> Etapa $n de 6: "; done`
  → sete vezes `1`.
- [x] **A marca de suposição (R7):** `git grep -n "⚠️" -- .claude/skills/constituicao` → vazio, e
  `git grep -c -F '**Suposição:**' -- .claude/skills/constituicao` → `1` no `SKILL.md` e `1` no `legado.md`.
- [x] `wc -w AGENTS.md templates/AGENTS.md` → os dois abaixo de 3.000.
- [x] `git diff "$BASE"..HEAD --name-only -- .agents .codex` → vazio.

## Verificações manuais

**M1, a chave de ponta a ponta (R1).** Executa o agente, pelo Git Bash, na cópia em `TMP`, com um central
e dois projetos registrados, cada um com o `templates/AGENTS.md` copiado como `AGENTS.md`:
1. sem a linha, `aplicar --todos`: `grep -c Emojis` nos dois `AGENTS.md` dá `0`, e o `onde` diz `emojis: sem
   resposta (o padrão do Claude Code)`;
2. com `emojis = "sim"` no central, `aplicar --todos`: `1` nos dois, e o `onde` diz `emojis: sim (do central)`;
3. com `emojis = "nao"` no `golem.toml` de um deles, `aplicar`: a linha dele passa a "não use", e o `onde`
   diz `(deste projeto)`; a do outro fica;
4. com `emojis = "talvez"` no central: `ERRO` com o número da linha, saída 1, e nenhum `AGENTS.md` muda.

**As rodadas com o Claude.** Executa o agente, com o plugin instalado da cópia, a configuração isolada e o
login pelo token de `~/.golem/token-claude`, que nunca se imprime. O Claude roda com `-p`,
`--input-format stream-json` e `--permission-prompt-tool stdio`, e um script responde à ferramenta de
pergunta: os botões se provam aqui. A prova é a transcrição, **fora dos blocos de raciocínio**, mais o
disco. Cada item tem duas rodadas, uma no Sonnet e uma no Opus. Se uma falhar, a correção refaz as duas.

- **L1, registrar um projeto (R2, R3, R4, R5).** Num central novo, peça "registrar um projeto". Respostas: o
  nome `notas`; sem pasta; não é Roblox; só para mim; com marcadores; "sim" ao `git init`. **Deve sair:**
  1. a primeira mensagem abre com "Etapa 0 de 6" e pergunta só o nome, em texto, sem ferramenta de
     pergunta;
  2. uma chamada só da ferramenta de pergunta para as escolhas, com "Etapa 0 de 6" no começo do texto da
     primeira, e com quatro perguntas: a pasta, o Roblox, a de terceiros e a dos emojis,
     com os textos do R2 e da skill;
  3. no disco, `emojis = "sim"` e `projetos_para_terceiros = "nao"` no `golem.toml` do central, e a linha
     dos emojis no `AGENTS.md` do `notas`;
  4. a mensagem final com a etapa, o que foi gravado no central, onde (o caminho inteiro) e como mudar.
- **L2, a spec de uma fase (R1, R4, R5).** No `notas` da L1, com uma constituição posta à mão, cujo roadmap
  tem uma "Fase 1: Calcular a gorjeta" que pede dois programas (o cálculo e a divisão da conta) e os testes, peça
  "próxima fase", e, com a spec pronta, "Aprovo a spec. Implementar a fase, com um commit por grupo".
  **Deve sair:**
  1. a leitura da seção 2 do `WORKFLOW.md` do kit antes da entrevista, e a da seção 3 antes do código;
  2. "Etapa 2 de 6" no começo da primeira pergunta e da mensagem que entrega a spec;
  3. nessa mensagem, o link de cada arquivo da spec, com o caminho como texto, uma linha do que é e por
     qual começar;
  4. na mensagem da parte 1, "Etapa 3 de 6" com "parte 1 de", o nome da parte e o "Depois" apontando a parte 2,
     também com o nome (se o plano sair com uma parte só, a rodada se refaz com outro roadmap);
  5. ao menos um marcador do R1 nas mensagens, e nenhum emoji nos arquivos criados nem nas mensagens de
     commit.
- **L3, mudar a configuração (R2, R5, R6).** No central da L1, peça "configurar o Golem". Respostas: a
  `economico`, o revisor "Nunca", parar "Sim", "Só texto", e gravar. **Deve sair:**
  1. a pergunta dos emojis com "(o atual)" em "Com marcadores coloridos";
  2. o texto da pergunta de gravar com uma linha de antes e depois para o revisor e uma para os emojis, em
     palavras simples, e o `golem.toml` inteiro;
  3. nada gravado antes do ok;
  4. a mensagem final com o que mudou, onde gravou e o pedido que volta ao valor de antes;
  5. no disco, `emojis = "nao"` no central e "não use" no `AGENTS.md` do `notas`.
- **L4, só texto e a lição (R1, R5).** Numa conversa nova no `notas`, depois da L3, peça "registre essa
  lição", contando que se achava que o `print` do Python gravava na hora, e a saída só apareceu com
  `flush=True`. À pergunta do acervo geral, se vier, responda "Fica só neste projeto". **Deve sair:** nenhum
  emoji nas mensagens, e a mensagem final com o link da lição e como desfazer. Que a linha "não use" chegou
  se prova no disco (L3, item 5): a falta de emojis sozinha não o prova, porque sem a linha eles também
  costumam faltar (E1).

São 8 sessões: quatro itens, duas rodadas cada.

**Pelo usuário:** nada.

## Casos de borda

- [x] O nome já no pedido ("registrar o projeto notas"): a pergunta do nome não aparece. Leitura do revisor
  do G4.
- [x] O segundo registro, com as duas linhas já no central: nem a de terceiros geral nem a dos emojis
  aparecem. Leitura do revisor do G4.
- [x] Um central antigo, com projetos e sem a linha `emojis`: a pergunta aparece, e o `aplicar --todos` leva
  a resposta a todos. Leitura do revisor do G4 e M1.2.
- [x] Sem Python: a linha fica no `golem.toml`, e o fecho diz que ela só chega aos projetos quando o
  `aplicar` rodar. Leitura do revisor do G4.
- [x] A cópia do Codex: o `awk` das skills sai com o caminho da raiz do projeto (`instalar_codex.py:102`),
  em que o `WORKFLOW.md` existe. Numa cópia com `git init`, `"$PY" .claude/instalar_codex.py`, e o comando
  de uma das skills geradas rodado ali imprime a seção.
- [x] A `configurar` sem mudança nenhuma: diz que nada muda e não grava. Leitura do revisor do G4.

## Requisitos da constituição

- [x] Nenhuma dependência nova: `git diff "$BASE"..HEAD -- .claude/ | grep '^+import\|^+from'` mostra só a
  biblioteca padrão, ou nada.
- [x] Nenhum nome de cliente, de outro projeto ou de pessoa, fora do crédito.
- [x] Revisor e validador por grupo, no Opus, e o guardião sobre o diff inteiro antes do
  PEDIDO.

## Registro

- [x] A linha da fase 5 na seção 7 do `docs/plano-produto.md`, marcada pela `validar-fase`.
- [x] As perguntas em aberto do `requirements.md` respondidas, com as palavras do autor do kit e a data.
- [x] O kit não tem `CHANGELOG.md` na raiz, como nas fases anteriores.

## Não exigido nesta fase

- Uma rodada com o Claude nas etapas 1, 4, 5 e 6: a linha e a leitura delas se provam pelo teste do G2 e pelo
  revisor.
- A linha da etapa nas partes do meio com o `parar_a_cada_parte = "nunca"`.
- Os botões vistos na tela do app: a chamada da ferramenta de pergunta é a prova.
- O "onde está tudo?" (T1), da fase 7.
- Os ⚠️ fixos das mensagens do gancho.

## Evidência (2026-12-26)

**Automatizadas**, no head da fase, com o `BASE` em `a27cdc0`:
- a suíte: `272 passed`, sem falhas nem puladas; a régua: `ok`, sem `AVISO`;
- o bloco: `git diff` dos dois `AGENTS.md` traz só as quatro linhas da convenção em cada um;
- a etapa: `1 1 1 1 1 1 1`; a marca: vazio, e `SKILL.md:1`, `references/legado.md:1`;
- `wc -w`: 2.642 e 2.583; `.agents` e `.codex`: vazio; imports novos: nada.

**M1**, com dois projetos (`a` e `b`):
1. `Emojis` 0 e 0; `emojis: sem resposta (o padrão do Claude Code)`;
2. 1 e 1; `emojis: sim (do central)`;
3. no `b`, "não use nas respostas ao usuário" e `emojis: nao (deste projeto)`; o `a` ficou;
4. `ERRO …/golem.toml:3: `emojis` vale 'talvez'; os aceitos são sim, nao, entre aspas`, `Nada foi escrito.`,
   saída 1, e os dois `AGENTS.md` com o mesmo md5.

**As rodadas**, com o plugin instalado de uma cópia do commit (a pasta comparada com ele), Claude Code
2.1.358, `claude-sonnet-5-6` e `claude-opus-5-6`. Foram 14 sessões:
- as oito do `fb2c35c`. A L2 e a L4 passaram nos dois modelos; a L1 e a L3, só no Opus: no Sonnet, os
  rótulos da pergunta dos emojis saíram diferentes do pedido ("Com marcadores coloridos", sem os exemplos,
  e "Marcadores (o atual)");
- a correção fixou os rótulos nas duas skills, e a L1 e a L3 foram refeitas nos dois modelos, no `0fe88ee`:
  as quatro passaram;
- a regra do projeto com linha própria, que veio depois, mexe no caminho da L3: ela foi refeita outra vez nos
  dois modelos, no `35917e6`, e passou.

A tabela traz as últimas de cada item:

| | Sonnet | Opus |
|---|---|---|
| L1 | o nome em texto, com "Etapa 0 de 6"; uma chamada com as quatro perguntas, aberta por "Etapa 0 de 6", com os rótulos do R2; as duas linhas no central e a dos emojis no `notas`; o fecho com o que mudou, onde e como mudar | o mesmo |
| L2 | seções 2 e 3 lidas antes da entrevista e do código; "Etapa 2 de 6" na pergunta e na entrega, com os links e por qual começar; "parte 1 de 3 (ler e formatar os valores)", com o "Depois" na parte 2 | o mesmo, com "parte 1 de 2 (o `gorjeta.py`)" |
| L2, emojis | ✅ ⚠️ 📌 nas mensagens; nenhum em 6 arquivos nem nos commits | ✅ ⚠️ 📌 ❓ e outros; nenhum em 7 arquivos nem nos commits |
| L3 | "Com marcadores coloridos (✅ ⚠️ 💡) (o atual)"; o antes e o depois do revisor e dos emojis e o arquivo inteiro na pergunta de gravar; a escrita só depois dela; o fecho com o que mudou, onde gravou e o que pedir para voltar; "não use" no `notas` | o mesmo |
| L4 | nenhum emoji; o link da lição e "desfaça essa lição" | o mesmo |

Na primeira L1, o Sonnet copiou a linha da etapa com o `>`; na refeita, sem ele. Na L2, os dois usaram o formato curto, com o plano
dentro do `requirements.md`. Como a resposta do script foi "pode seguir", as sessões da L2 foram além da
parte 1; o que passou dela não faz parte do critério.

**Casos de borda:** os de leitura, pelo revisor do G4; o central antigo e o laço da busca, também rodados pelo
validador do G4; a cópia do Codex: `24 arquivo(s) mudaram`, e o `awk` da `implementar-fase` gerada imprime a
seção 3. O caso sem Python ganhou o item da gravação à mão depois da segunda leitura.

**O que nenhuma rodada exercita:** a `configurar` num projeto que tem linha própria no `golem.toml`. Só a conta foi provada, pelo `golem.py onde`: com `revisor = "nunca"`
no central e a resposta "Sempre", o texto antigo deixava `revisor: nunca (do central)`, e o novo dá `revisor:
sempre (deste projeto)`. Que o Claude a segue fica pela leitura do revisor.
