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
  Depois do guardião: 315 (1 novo). Com a `estilo` corrigida pela M2: 315.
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

- **L6, o exemplo segue o texto do usuário (R1).** Entrou em 2026-12-31, por um achado do guardião. Sonnet e Opus, no
  projeto da L1. **Deve sair:**
  1. o usuário corrige a regra do `faz_` para "função interna começa por `_`": a skill troca o exemplo por uma linha
     que segue o texto dele, pergunta de novo e só então grava;
  2. ele muda a do `# fim` para `# final`, que nenhum programa usa: a skill diz isso e não grava o exemplo antigo.

**M2, três programas reais (o "pronto" do roteiro, dividido em 2026-12-30).** O agente roda a skill `estilo`, no
Opus, sobre cópias de três programas de código aberto que vêm com o Python 3.12, com a mesma pessoa no aviso de
copyright de cada um: `logging/config.py`, `venv/__init__.py` e o `scripts.py` do `distlib` (dentro do `pip`). As
cópias ficam numa pasta fora do projeto de teste, e um script aprova todas as regras (numa contradição, a primeira
opção). Depois, um agente que não propôs as regras confere cada uma contra os arquivos. **Deve sair:**
1. ao menos três regras, cada uma com o exemplo na linha citada;
2. cada regra se repete em pelo menos dois dos três programas, e os casos que a contrariam são minoria, com os números;
3. nenhuma é risco, formatação pura ou o que todo código da linguagem já faz;
4. gravadas só as aprovadas, com o texto aprovado, sem nome de pessoa nem o caminho dos programas; a régua sem
   `AVISO`; e os três programas iguais, byte a byte.

No registro entram só as contagens. É uma sessão. **O que ela não prova:** que as regras são o gosto de alguém. Isso
fica para a primeira pessoa com código próprio (seção 7 do `docs/plano-produto.md`, "Fica para quando acontecer").

**M3, o jogo do Roblox (R4).** O autor do kit abre no Studio um jogo de teste; o resto é do agente. Peça
"monte o catálogo". Esperado: a linha com o caminho `game.…` e um trecho que está no script, lido pelo
`script_read`, e a régua sem `AVISO`. É uma sessão, no Sonnet. Sem o Studio, fica `[~]`, com o motivo.

### O que saiu, de 2026-12-29 a 2026-12-31

- **M1:** `[x]`. As quatro saídas como esperado, com o código de saída 0, 0, 0 e 1.
- **L1, Sonnet e Opus:** `[x]`. Uma pergunta por regra, com o exemplo, e as linhas citadas conferem no arquivo.
  Gravadas só as três aprovadas (as duas marcas e um lado da contradição). O `except: pass` saiu como risco. Os três
  programas ficaram iguais, e o `app/estoque.py` não foi lido. O segundo pedido tirou só a do `# fim`. O projeto
  de teste não tinha o índice das lições, e a régua acusou só isso; com o índice gerado, `ok`, sem `AVISO`.
  Rodou mais quatro vezes em 2026-12-30, com as correções da M2. Na primeira, o Opus **falhou** no item 4: a busca da
  contagem leu o `app/estoque.py`. Com o caminho de cada arquivo exigido, as três seguintes passaram nos dois modelos.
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
  `spec-de-fase`. A segunda rodada, com o texto novo, deu o mesmo. Com a L1 e a L2 repetidas, são
  29 sessões, e não 13, mais uma de ensaio e três paradas no começo, para um acerto no texto.
- **L6, Sonnet e Opus:** `[x]`, em 2026-12-31, em quatro sessões. No caso 1, os dois trocaram o
  exemplo por `def _e_util(dia):`, disseram por quê e perguntaram de novo. No caso 2, os dois avisaram que nenhum
  programa tem `# final` e mostraram, como exemplo, o que o usuário escreveu, sem arquivo. O caso 1 pediu uma segunda
  sessão por modelo: na primeira, o script de respostas aprovou a regra em vez de corrigi-la.
- **M2, Opus:** `[x]`, em 2026-12-30, em cinco rodadas, com a resposta do autor do kit de 2026-12-31
  (o critério 3, abaixo). Um agente que não propôs as regras contou as da 1ª, 3ª, 4ª e 5ª no código. Todas
  gravaram o texto aprovado, sem nome nem caminho, com os programas iguais e a régua sem `AVISO`, só com a falta do
  índice.
  - **1ª: não passou.** De sete regras, uma dizia três coisas, e o código só sustentava uma. A skill passou a conferir
    cada afirmação e a mostrar a contagem na pergunta.
  - **2ª: não foi ao conferente,** porque a skill mudou antes: a L1 ao lado leu um arquivo a mais, e esta trouxe a regra
    "a docstring longa começa na linha de baixo", que a conversa da fase tomou por formatação.
  - **3ª: não passou.** Seis de sete se sustentaram; a sétima vinha de uma conta "cerca de", e os contrários eram
    maioria em dois programas. A skill passou a pedir casos listados e a dizer que sete é o teto, não a meta.
  - **4ª: passou.** Sete regras, com as contagens iguais às do conferente. Depois dela, a revisão achou que o empate
    entre dois jeitos cortava os dois; corrigido, a rodada se refez.
  - **5ª: passou.** Sete regras, com os sete exemplos no lugar citado: 83 x 0, sem exceção, 31 x 1, 15 x 2, 29 x 6, 9 x 2 e
    55 x 11. Seis contagens das perguntas são iguais às do conferente; numa, a pergunta dizia 3 contrários, e são 2.
  - **O critério 3, decidido pelo autor do kit:** o lugar do texto na docstring é formatação ou estilo? A regra da
    docstring voltou na 5ª. Pela letra da definição aprovada de formatação pura, "espaços, aspas, largura da linha" (R1),
    ela é estilo, e a rodada passa. A skill da 3ª à 5ª dizia também "onde a linha quebra", um acréscimo da conversa da
    fase, sem aprovação, que a reprovaria; ele saiu. A resposta dele, em 2026-12-31: "A", a opção "é estilo". A rodada passa.
  - **O que mudou na skill depois da 5ª,** e a M2 não repetiu: saiu o "onde a linha quebra", e entraram as duas frases do
    guardião, o exemplo de uma linha só e o exemplo que segue o texto do usuário. A L6
    rodou com elas. Do que a L1 pede, só o "tirar" não repetiu. Depois da L6, a revisão acertou mais duas frases: usar a
    linha de exemplo que o usuário já escreveu, como os dois modelos fizeram, e a linha única também no "pôr de volta".
  - **Fica dito:** a regra do `%` perde num dos três programas; os exemplos do `if`/`else` e da docstring tinham
    mais de uma linha, e o R2 pede uma, o que a skill agora diz (como as duas regras saem com uma só, ninguém viu);
    e a do `:param` devia ter vindo como contradição: a instrução funcionou na L1 e no `%`, e ali não, embora a pergunta
    dissesse que os contrários estão todos num programa. Se as regras são o gosto de alguém, ninguém confirmou.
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
- [x] Nenhum nome de cliente, de outro projeto ou de pessoa, fora do crédito, e nada dos programas do autor do
  kit. O `logging`, o `venv`, o `distlib` e o `pip` são citados de propósito, para repetir a M2: são públicos.
- [x] Revisor e validador por grupo, no Opus (o G4, só de texto, com o revisor), e o guardião sobre o diff inteiro
  antes do PEDIDO. O guardião leu duas vezes, até `87856ec` e até `bbe4bb6`, sem bloqueio no fim; as correções da segunda
  leitura, só de texto, passaram pelo revisor.

## Registro

- [x] A linha da fase 6 na seção 7 do `docs/plano-produto.md`, marcada pela `validar-fase`.
- [x] As perguntas em aberto do `requirements.md` respondidas, com a data: a do Studio, pela M3; a dos programas, com
  as palavras do autor do kit.
- [x] O kit não tem `CHANGELOG.md` na raiz, como nas fases anteriores.

## Não exigido nesta fase

- O estilo em mais de um projeto (6d), a chave `riscos` e os combinados (6c).
- Um catálogo do próprio kit.
- A `estilo` rodada num jogo do Roblox: a M3 é só da `catalogo`.
- A `estilo` e a `catalogo` rodadas no Codex: a prova é a cópia gerada.
- Que o agente siga toda regra em toda linha: a L3 prova que ela chega e é seguida num arquivo novo; o resto é
  do revisor.
