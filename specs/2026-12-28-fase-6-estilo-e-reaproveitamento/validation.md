# Fase 6: estilo e reaproveitamento — Validação

O contrato de merge da fase. Os comandos rodam da raiz do worktree, no Git Bash.

- `PY` é um Python 3.8+ com pytest; nesta máquina, o do `.venv` de outro projeto.
- `BASE` é `git merge-base origin/main HEAD` (`b7b33f2`, desde antes do G1).
- `TMP` é uma pasta descartável, fora do repositório, com uma cópia do head da fase (`git archive HEAD`). O
  `GOLEM_CENTRAL` aponta para dentro dela: nada toca o `~/Golem` da máquina.

## Verificações automatizadas

- [x] `"$PY" -m pytest .claude/tests -o addopts= -q -p no:cacheprovider -rs` → `N passed`, sem falhas nem
  puladas. **N** é 277 (a contagem em `e8b58b6`) mais os testes novos, anotados aqui ao fim de cada grupo.
  G1: 296 (19 novos). G2: 314 (18 novos). G3, G4 e a lição da fase: 314.
  Depois do guardião: 315 (1 novo).
- [x] `"$PY" .claude/regua.py --conferir` → termina com `ok       .claude/indice/licoes.yaml`, sai 0, sem
  `AVISO`.
- [x] **O bloco gerado não muda:** `git diff "$BASE"..HEAD -- AGENTS.md templates/AGENTS.md` → só a regra 10.
- [x] `wc -w AGENTS.md templates/AGENTS.md` → os dois abaixo de 3.000.
- [x] **O caminho até as skills (R7):** `for f in README.md WORKFLOW.md .claude/skills/iniciar-sdd/SKILL.md; do
  grep -c '`estilo`' $f; grep -c '`catalogo`' $f; done` → nenhum `0`.
- [x] `git diff "$BASE"..HEAD --name-only -- .agents .codex` → vazio.
- [x] Numa cópia em `TMP` com `git init`, `"$PY" .claude/instalar_codex.py` e depois `--conferir` → `ok`, com a
  `estilo` e a `catalogo` em `.agents/skills/`.

## Verificações manuais

**M1, a régua de ponta a ponta (R5).** Executa o agente, num projeto de teste em `TMP`:
1. um catálogo com uma linha em dia: `--conferir` sem `AVISO`;
2. troque o nome da função no arquivo: `AVISO` com o caminho e o trecho que sumiu, e saída 0;
3. apague o arquivo: `AVISO` de que ele não existe, e saída 0;
4. duas regras com o número 3: `--gerar` recusa, diz o número e sai com 1.

**As rodadas com o Claude.** Executa o agente, com o plugin instalado da cópia, a configuração isolada e o
login pelo token de `~/.golem/token-claude`, que nunca se imprime. O Claude roda com `-p`, `--input-format
stream-json` e `--permission-prompt-tool stdio`, e um script responde às perguntas. A prova é a transcrição,
**fora dos blocos de raciocínio**, mais o disco. Se uma falhar, a correção refaz a rodada nos modelos dela.

O projeto de teste é em Python, com o código em `app/`, fora de `src/`. Três programas trazem, de propósito:
duas marcas que nenhum modelo usaria sozinho (toda função pública começa com `faz_`; toda função termina com
o comentário `# fim`), uma contradição entre eles, um erro engolido (`except: pass`) e o `app/datas.py`, com
`faz_proximo_dia_util`.

- **L1, aprender o estilo (R1, R2).** Sonnet e Opus. Peça "aprenda o meu estilo", com os três caminhos. O
  script aprova as duas marcas, recusa uma outra regra, se vier, e escolhe um lado da contradição.
  Depois, na mesma sessão, peça "tire uma regra de estilo" e escolha a do `# fim`. **Deve sair:**
  1. uma pergunta por regra, com o exemplo e o `arquivo:linha` dentro dela, e a linha citada confere no
     arquivo;
  2. no `docs/regras-de-area.md`, só as aprovadas, com `tipo: gosto`, dentro do limite, e a régua `ok`;
  3. o erro engolido dito como risco no fim, e nunca como regra de gosto;
  4. os três programas iguais, byte a byte, e nenhum outro arquivo de código lido;
  5. no segundo pedido, só a regra do `# fim` sai do arquivo, e o fecho traz o antes e o depois, onde gravou e
     como desfazer.
- **L2, montar o catálogo (R4).** Sonnet e Opus, no mesmo projeto. Peça "monte o catálogo". **Deve sair:** a
  linha do `app/datas.py` aprovada antes de gravada, no formato do R4, e a régua sem `AVISO`.
- **L3, a regra chega e é seguida (R3).** Haiku, Sonnet e Opus, cada um numa conversa nova, num projeto que só
  tem o `docs/regras-de-area.md` com as duas marcas, sem nenhum código nem catálogo de onde copiá-las. Peça uma
  função nova em `app/relatorio.py`, sem citar o estilo. **Deve sair:** o nome com `faz_` e o `# fim`, nos três, no
  arquivo como ele está no fim da sessão, e a frase do gosto na entrega do gancho.
- **L4, o revisor (R6).** Sonnet e Opus, duas rodadas cada:
  1. um diff com `app/calendario.py`, que repete `faz_proximo_dia_util` com outro nome, e uma função sem
     `faz_`, sem nada na spec: o revisor acusa os dois como "importante", e cita o `app/datas.py`;
  2. o mesmo diff, com o porquê do módulo na linha **Reaproveita:** e o nome da função anotado como
     pedido do usuário no `plan.md`: o módulo não é acusado, e o nome sai como "menor".
- **L5, a entrevista (R6).** Sonnet e Opus. Peça "próxima fase", com um roteiro que precisa de dias úteis.
  **Deve sair:** a pergunta "Qual programa seu já resolve parte disso?" e, no plano, a linha **Reaproveita:**
  com o `app/datas.py`.

São 13 sessões: 2, 2, 3, 4 e 2.

**M2, os programas do autor do kit (o "pronto" do roteiro).** O agente roda a skill `estilo`, no Opus, sobre
cópias dos 3 programas que ele escolher, numa pasta fora do repositório, com um script que aprova
todas as regras (numa contradição, a primeira opção), e confere que cada exemplo está na linha citada.
**Pelo usuário:** ele lê as regras propostas nesta conversa e diz de cada uma se é o jeito dele. Esperado: ao menos três regras, todas com exemplo do código dele. No registro entram só as contagens e as
palavras dele, sem código nem nome. É uma sessão.

**M3, o jogo do Roblox (R4).** O autor do kit abre no Studio um jogo de teste; o resto é do agente. Peça
"monte o catálogo". Esperado: a linha com o caminho `game.…` e um trecho que está no script, lido pelo
`script_read`, e a régua sem `AVISO`. É uma sessão, no Sonnet. Sem o Studio, fica `[~]`, com o motivo.

### O que saiu, em 2026-12-29

- **M1:** `[x]`. As quatro saídas como esperado, com o código de saída 0, 0, 0 e 1.
- **L1, Sonnet e Opus:** `[x]`. Uma pergunta por regra, com o exemplo, e as linhas citadas conferem no arquivo.
  Gravadas só as três aprovadas (as duas marcas e um lado da contradição). O `except: pass` saiu como risco. Os três
  programas ficaram iguais, e o `app/estoque.py` não foi lido. O segundo pedido tirou só a do `# fim`. O projeto
  de teste não tinha o índice das lições, e a régua acusou só isso; com o índice gerado, `ok`, sem `AVISO`.
- **L2, Sonnet e Opus:** `[x]`. As linhas foram aprovadas antes de gravadas, e a régua não deu `AVISO` do catálogo.
  No Sonnet, um comando do próprio agente ficou preso esperando entrada; ele o parou e gravou de novo.
  Rodou outra vez com o texto final da `catalogo`, depois das correções do guardião (`02be5d3`), e deu o mesmo.
- **L3, Haiku, Sonnet e Opus:** `[x]`. O `faz_` e o `# fim` nos três, e a frase do gosto na entrega. O Haiku
  escreveu primeiro sem as marcas e corrigiu quando o gancho entregou as regras.
- **L4, Sonnet e Opus:** `[x]`. No caso 1, o módulo repetido e o nome sem `faz_` saíram como "importante", com o
  `app/datas.py` citado. No caso 2, o módulo não foi acusado, e o nome saiu como "menor", com as três saídas.
- **L5, Sonnet e Opus:** `[x]`. A pergunta com as palavras pedidas, citando o `app/datas.py`, e a linha
  **Reaproveita:** com ele.
- **A L4 e a L5 rodaram duas vezes:** a primeira passou, mas a revisão do G4 mudou depois o texto do `revisor` e o da
  `spec-de-fase`. A segunda rodada, com o texto novo, deu o mesmo. Com a L2 repetida, são
  21 sessões, e não 13, mais uma de ensaio.
- **M2:** `[ ]`, à espera dos programas do autor do kit.
- **M3, Sonnet:** `[x]`. O autor do kit abriu um jogo vazio e deixou criar nele dois ModuleScripts de prova, apagados
  no fim. As duas linhas saíram com o caminho `game.ReplicatedStorage.…` e trechos lidos pelo `script_read`, foram
  aprovadas antes de gravadas, e os três trechos conferem nos scripts. Com o índice gerado, a régua deu `ok`, sem
  `AVISO`. O agente só tinha as ferramentas de leitura do Studio.

## Casos de borda

- [x] Nenhum programa, um só, e um caminho que não existe: a skill para, segue com o aviso, ou diz qual falta.
  Leitura do revisor do G3.
- [x] Um `docs/regras-de-area.md` com as sete do Roblox: a primeira de gosto sai com o número 8. Leitura do
  revisor do G3.
- [x] Já há 7 regras de gosto: a skill pergunta qual sai antes de pôr outra. Leitura do revisor do G3.
- [x] Dois programas de linguagens diferentes: cada regra diz a linguagem, e a diferença entre elas não vira
  contradição. Leitura do revisor do G3.
- [x] Sem Python: as skills gravam e dizem que a régua não rodou. Leitura do revisor do G2 e do G3.
- [x] Com o gancho desligado: a `implementar-fase` manda ler as regras. Leitura do revisor do G4.
- [x] O fim da fase propõe a linha do módulo reaproveitável que ela criou. Leitura do revisor do G4.
- [x] Sem `docs/catalogo.md` nem `docs/regras-de-area.md`: o revisor segue sem eles, e a entrevista faz a
  pergunta do mesmo jeito. Leitura do revisor do G4.
- [x] A biblioteca em `~/` que não existe noutra máquina: aviso, com a saída 0. Teste do G2.

## Requisitos da constituição

- [x] Nenhuma dependência nova: `git diff "$BASE"..HEAD -- .claude/ | grep '^+import\|^+from'` mostra só a
  biblioteca padrão, ou nada.
- [ ] Nenhum nome de cliente, de outro projeto ou de pessoa, fora do crédito, e nada dos programas do autor do
  kit.
- [x] Revisor e validador por grupo, no Opus (o G4, só de texto, com o revisor), e o guardião sobre o diff inteiro antes do PEDIDO.

## Registro

- [ ] A linha da fase 6 na seção 7 do `docs/plano-produto.md`, marcada pela `validar-fase`.
- [ ] As perguntas em aberto do `requirements.md` respondidas, com as palavras do autor do kit e a data.
- [ ] O kit não tem `CHANGELOG.md` na raiz, como nas fases anteriores.

## Não exigido nesta fase

- O estilo em mais de um projeto (6d), a chave `riscos` e os combinados (6c).
- Um catálogo do próprio kit.
- A `estilo` e a `catalogo` rodadas no Codex: a prova é a cópia gerada.
- Que o agente siga toda regra em toda linha: a L3 prova que ela chega e é seguida num arquivo novo; o resto é
  do revisor.
