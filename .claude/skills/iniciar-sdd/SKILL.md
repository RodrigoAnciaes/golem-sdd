---
name: iniciar-sdd
description: Prepara um projeto para o Golem e, no Golem central, registra o projeto e liga o kit nele. Pergunta o nome, se já existe uma pasta, se o projeto é um jogo do Roblox e, uma vez, se o usuário faz projetos para estúdios ou outras pessoas e se quer respostas com emojis; copia o AGENTS.md, as lições e os modelos, liga o plugin no projeto e gera o índice. Use quando o usuário disser "registrar um projeto", "registrar um jogo", "começar um projeto novo", "iniciar SDD neste projeto", "preparar o projeto para specs" ou invocar /iniciar-sdd.
license: "MIT. © 2026 Rodrigo Anciães Patelli. Golem SDD, https://github.com/RodrigoAnciaes/golem-sdd (texto em .claude/LICENSE)"
---

# Iniciar um projeto no Golem

**Lê:** o registro dos projetos (`projetos.md`, no Golem central) e a pasta do projeto, para ver o
que já existe.
**Escreve:** na pasta do projeto, **só o que falta**: o `AGENTS.md`, o `CLAUDE.md`, as lições, os
modelos, a `specs/`, o índice, o `.gitignore` e o "ligado" do plugin; num jogo do Roblox, também o
extra Roblox (passo 5). No central, a linha do projeto no `projetos.md` e, no primeiro registro, as
linhas `projetos_para_terceiros` e `emojis` do `golem.toml` do central.
**Decide:** o que já existe e não deve ser recriado. Sobrescrever o `AGENTS.md` de um projeto vivo
apaga regra comprada com falha. **Não escreve a constituição**: isso é a skill `constituicao`,
chamada depois, já na pasta do projeto.

Os arquivos do kit (os modelos, a régua, o `golem.py`) moram na pasta do kit, e o caminho dela sai
da pasta desta skill: `${CLAUDE_SKILL_DIR}/../../..`. Nos comandos abaixo, `KIT` é essa pasta. O
Bash não guarda variáveis de uma chamada para a outra: cada bloco a define de novo. Se a primeira
linha disser `ERRO`, pare: sem o kit, nada abaixo funciona.

## A etapa

Antes de tudo, releia a seção desta etapa no `WORKFLOW.md` do kit, e só ela:

```bash
awk '/^## 0\./{d=1; print; next} /^## /{d=0} d' "${CLAUDE_SKILL_DIR}/../../../WORKFLOW.md"
```

Confira com ela o que você vai fazer: o que entra, o que sai e o que o usuário decide.

A **linha da etapa** é a que começa por `> Etapa 0 de 6`. Ela vai, copiada sem o `>`, em dois lugares: no
começo do texto da primeira pergunta com botões e na primeira linha de toda mensagem que termina o
turno. Nunca solta entre duas ferramentas: ali o texto não chega ao usuário.

Se o comando não achar o arquivo, siga para o passo 1, que diz se o caminho do kit está errado. No modo
cópia, ele só falta até a cópia: rode o comando de novo no passo 9, logo depois de copiar o
`WORKFLOW.md`, e até ali as mensagens saem sem a linha.

## 1. Ver o modo e o que existe

```bash
KIT=$(cd "${CLAUDE_SKILL_DIR}/../../.." && pwd)
[ -f "$KIT/.claude/golem.py" ] || echo "ERRO: não achei o kit em $KIT; use a pasta de 'Base directory for this skill', três níveis acima"
raiz=$(cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" && pwd)
if [ -f "$KIT/.claude-plugin/plugin.json" ] && [ "$KIT" != "$raiz" ]; then
    echo "modo plugin; central: ${GOLEM_CENTRAL:-$HOME/Golem}"
    cat "${GOLEM_CENTRAL:-$HOME/Golem}/projetos.md" 2>/dev/null
else
    echo "modo cópia: o kit mora no próprio projeto"
fi
```

- **Modo plugin (o Golem central):** siga os passos 2 a 8. Esta conversa roda na pasta do central
  (`~/Golem`), que tem o plugin ligado; o projeto fica noutra pasta, e o trabalho nele é numa
  sessão nova, aberta lá.
- **Modo cópia** (o kit copiado dentro do projeto, como no Codex): vá direto ao passo 9.

## 2. Perguntar

**Primeiro, leia o que o central já sabe**, numa chamada só sua, e leia a saída antes de perguntar: que
perguntas aparecem depende dela. Rode a busca a cada registro, mesmo que ela já tenha rodado nesta
conversa: as linhas podem ter mudado à mão desde então.

```bash
for chave in projetos_para_terceiros emojis; do
    grep -E "^[[:space:]]*${chave}[[:space:]]*=" "${GOLEM_CENTRAL:-$HOME/Golem}/golem.toml" 2>/dev/null \
        || echo "${chave}: sem a linha; pergunte uma vez"
done
```

A linha `emojis` vale já nas suas mensagens: a pasta do central não tem `AGENTS.md` que a traga. Com
`"sim"`, use marcadores (✅ feito, ❌ falhou, ⚠️ atenção, 💡 recomendação, ❓ espera resposta), um por
item que merece atenção, e nunca em arquivo. Com `"nao"`, nenhum emoji. Sem a linha, fale como sempre,
até a resposta da pergunta 7.

As perguntas têm sempre a mesma forma, em duas partes. Só sem a ferramenta de pergunta (fora do Claude
Code) elas vão todas, com a do nome, em texto numerado, numa mensagem só.

### Parte 1: o nome, em texto

1. **"Qual é o nome do projeto?"** O nome entra numa linha da tabela do registro: sem `|` e sem
   quebra de linha.

A mensagem traz a linha da etapa e esta pergunta, e o turno termina ali. O nome é de digitar: não use a
ferramenta de pergunta para ele, nem o ponha num botão. Quem já disse o nome no pedido ("registrar o
projeto notas") pula esta pergunta.

Com o nome em mãos, dito agora ou no pedido, confira o registro (a lista do passo 1). Se o projeto já
está lá, diga isso e pergunte se é para conferir o que falta nele, em vez de registrar de novo. Na
conferência, a pasta e o "para terceiros" vêm do registro: a caixa da parte 2 leva só a 3, quando o
registro diz `não`, e as gerais que faltarem (a 4 e a 7); sem nenhuma, não há caixa. Com
"Sim, às vezes" na 4, a 5 também se faz. A coluna `Roblox` do registro diz se o
extra entra: com `sim`, confira também o passo 5. Com `não`, faça de novo a pergunta 3: quem
respondeu "não" por engano marca o projeto com o "sim", e aí o `registrar` do passo 6 roda com o
`--roblox`, e o passo 5 também.

### Parte 2: o resto, numa caixa só de botões

**Uma chamada só** da ferramenta de pergunta, com todas as que valem para este registro: a 2, a 3, a 4
ou a 5, e a 7. São no máximo quatro, o limite da ferramenta. O texto da primeira começa pela linha da
etapa. Com a ferramenta à mão, nunca as faça em texto numerado, nem uma por vez.

2. **"Você já tem uma pasta para este projeto?"**
   - "Não: crie em `projetos/<nome>/`, no Golem central (Recomendado)": uma pasta por projeto,
     dentro do central;
   - "Sim, tenho": o caminho se pede depois, em texto.
3. **"Este projeto é um jogo do Roblox?"**, com dois botões, nenhum recomendado: "Não" e "Sim, um
   jogo do Roblox (o Golem prepara o projeto para o Roblox Studio)". Com o "sim", o `registrar` do
   passo 6 leva o `--roblox`, e o passo 5 (o extra Roblox) roda depois do passo 4. Com o "não", o
   projeto não recebe nada do Roblox.

**Para quem é o projeto.** O Golem tem um acervo geral de lições, no central, que todos os projetos
do usuário leem; o que se aprende num projeto feito para outra pessoa não vai para lá. A pergunta
tem dois níveis, para não pesar em quem faz projetos só para si. Quem decide é a linha
`projetos_para_terceiros`:

4. **Sem a linha** (o primeiro registro): **"Você costuma fazer projetos para estúdios ou outras
   pessoas?"** ("Não, só para mim (Recomendado)" e "Sim, às vezes"). A resposta vira, no passo 6, a
   linha `projetos_para_terceiros = "nao"` ou `"sim"`. Ela não se pergunta de novo; para mudar, a
   linha se troca à mão. Com "sim", num central que já tem projetos registrados, diga no fecho (passo
   8) que eles ficaram como "para mim", e que o usuário diga se algum é para outra pessoa.
5. **Com `"sim"`**, pergunte por projeto: **"Você faz este projeto para você mesmo, nos seus
   próprios repositórios, ou para um estúdio ou outra pessoa?"**, com, no texto da pergunta: "Se
   for para outra pessoa, o Golem não leva nada deste projeto para o acervo geral, que todos os
   seus projetos leem, porque o que se aprende nele pertence a quem encomendou." ("Para mim" e
   "Para um estúdio ou outra pessoa"). Com a segunda, o `registrar` do passo 6 leva o
   `--terceiros`.
6. **Com `"nao"`**, não pergunte por projeto: no fecho, diga em uma linha "se este projeto for de
   um estúdio ou de outra pessoa, me diga". Se o usuário disser, rode o `registrar` do passo 6 de
   novo com o `--terceiros`.

Nas perguntas e nas respostas ao usuário, a palavra é "para terceiros" ("um estúdio ou outra
pessoa"), nunca "cliente".

**Os emojis**, só sem a linha `emojis`:

7. **"Como você prefere as respostas?"**, com dois botões, nenhum recomendado: "Com marcadores
   coloridos (✅ ⚠️ 💡)" e "Só texto". Os rótulos são esses, inteiros, com os três marcadores no primeiro.
   Na descrição das duas: "Vale em todos os seus projetos, só nas
   respostas a você; nunca em código, commits nem arquivos." A resposta vira, no passo 6, a linha
   `emojis = "sim"` ou `emojis = "nao"`. Ela não se pergunta de novo; para mudar, o pedido é
   "configurar o Golem".

**Depois da caixa**, só duas respostas pedem mais uma parada, nesta ordem:

- "Sim, tenho" uma pasta: peça o caminho, em texto, e confira que ele existe;
- "Sim, às vezes", na 4: faça a 5, em botões.

## 3. A pasta e o git

```bash
# "Não, crie": o caminho é "${GOLEM_CENTRAL:-$HOME/Golem}/projetos/<nome>", e o mkdir -p o cria.
# "Sim, tenho": tire o mkdir -p; a pasta tem de existir, e o comando diz ERRO se não existir.
pasta=$(mkdir -p "<caminho>" && cd "<caminho>" && { pwd -W 2>/dev/null || pwd; }) || echo "ERRO: a pasta <caminho> não existe"
echo "pasta: $pasta"
topo=$(t=$(git -C "$pasta" rev-parse --show-toplevel 2>/dev/null) && cd "$t" && { pwd -W 2>/dev/null || pwd; })
echo "raiz do git: ${topo:-não é um repositório git}"
```

Se aparecer `ERRO`, pare e peça o caminho de novo: com a pasta vazia, o resto do passo age na pasta
corrente.

Daqui em diante, `<pasta>` é o caminho **absoluto** que o primeiro `echo` imprimiu (no Windows, na
forma `C:/...`, a mesma que o `registrar` grava no `projetos.md`), escrito por extenso em
cada comando (um `~` entre aspas não se expande, e um caminho relativo muda com o `cd`).

A pasta do projeto precisa ser a raiz de um repositório git: é onde as specs e as lições ganham
histórico, e a régua só indexa o que o git conhece.
- Se não for um repositório, pergunte antes de rodar `git init`. Se o usuário recusar, pare aqui:
  sem git, a régua recusa o índice.
- Se o `--show-toplevel` der **outra** pasta (a do projeto está dentro de outro repositório), diga
  isso e pergunte se o projeto é aquela pasta de fora ou se a de dentro ganha um `git init` próprio.

## 4. Copiar o que viaja

Só o que falta: `cp -n` nunca sobrescreve. Se o projeto já tem algum destes arquivos, mostre a
diferença e proponha juntar à mão.

```bash
KIT=$(cd "${CLAUDE_SKILL_DIR}/../../.." && pwd)
cd "<pasta>"
cp -n "$KIT/templates/AGENTS.md" AGENTS.md
[ -f CLAUDE.md ] || printf '@AGENTS.md\n' > CLAUDE.md
cp -n "$KIT/WORKFLOW.md" WORKFLOW.md
mkdir -p docs/licoes docs/adr .github .claude specs
cp -n "$KIT/docs/operacao-das-conversas.md" docs/
for l in "$KIT"/docs/licoes/*.md; do
    case "${l##*/}" in   # as quatro lições do Roblox do kit ficam de fora (abaixo)
        o-studio-nao-acessa-o-datastore-por-padrao.md) ;;
        o-studio-recusa-salvar-a-copia-com-a-sessao-antiga-aberta.md) ;;
        o-agente-cria-script-pelo-execute-luau-sem-caminho.md) ;;
        proibir-pelo-efeito-deixa-a-brecha-do-que-nao-tem-o-efeito.md) ;;
        *) cp -n "$l" docs/licoes/ ;;
    esac
done
cp -n "$KIT/templates/adr.md" docs/adr/modelo.md
cp -n "$KIT/templates/CHANGELOG.md" CHANGELOG.md
cp -n "$KIT/templates/pull_request_template.md" .github/pull_request_template.md
cp -n "$KIT/.claude/LICENSE" .claude/LICENSE
```

- O `.claude/LICENSE` vai porque o `AGENTS.md` e as lições de exemplo são do kit, e a licença MIT
  pede o aviso junto.
- As lições de exemplo são as do kit, menos as quatro do Roblox, **nem num jogo do Roblox**: os
  gatilhos delas só casam com arquivos do kit (o guia do Roblox, o `validador.md`, o
  `licoes_relevantes.py`), que no Golem central ficam no kit, e não no projeto; copiadas, elas
  quase nunca chegariam pelo gancho. O que as duas do Studio ensinam está no guia do Roblox e no
  extra Roblox (o passo 5); as outras duas já viraram o gancho e o `validador.md`. A escolha das
  lições que o kit entrega é de uma fase futura.
- No `.gitignore` do projeto, acrescente as linhas que faltarem: `GERENTE.md`,
  `.claude/gancho-falhas.log` e `golem.local.toml`. O passo 6 põe a do "ligado".
- **Nada do kit além disso vai ao projeto:** nem a `.claude/tests/`, nem o
  `docs/plano-produto.md`, nem os scripts (a régua, o `golem.py`, o gancho), que rodam da pasta do
  kit. Fora do passo 5, nada de `templates/roblox/`.

## 5. O extra Roblox (só com o "sim" da pergunta 3)

O que a seção 2 do `docs/guia-roblox.md` do kit pede, feito aqui, só o que falta e sem sobrescrever
nada:

```bash
KIT=$(cd "${CLAUDE_SKILL_DIR}/../../.." && pwd)
cd "<pasta>"
cp -n "$KIT/templates/roblox/tech-stack.md" specs/tech-stack.md
cp -n "$KIT"/templates/roblox/licoes/*.md docs/licoes/
cp -n "$KIT/templates/roblox/regras-de-area.md" docs/regras-de-area.md
bloco() { tr -d '\r' < "$1" | awk '/^## Comandos reais/{d=1} d && /^---$/{exit} d'; }
if [ "$(bloco AGENTS.md)" = "$(bloco "$KIT/templates/AGENTS.md")" ]; then
    echo "Comandos reais: igual ao do modelo; troque"
elif [ "$(bloco AGENTS.md)" = "$(tr -d '\r' < "$KIT/templates/roblox/comandos-reais.md")" ]; then
    echo "Comandos reais: já é o do Roblox; nada a fazer"
else
    echo "Comandos reais: diferente do modelo; mostre a diferença e pergunte"
fi
```

- **O bloco "Comandos reais" do `AGENTS.md`** vai da linha `## Comandos reais` à linha `---`
  seguinte. Se a busca disser "igual ao do modelo", troque essas linhas, pela ferramenta de edição,
  pelo texto inteiro de `$KIT/templates/roblox/comandos-reais.md`, com uma linha em branco antes do
  `---`. Se disser "diferente do modelo" (um projeto vivo, com os comandos já preenchidos), mostre
  a diferença entre o bloco e o do Roblox e pergunte antes de trocar.
- Se o projeto já tinha um `specs/tech-stack.md` ou um `docs/regras-de-area.md`, o `cp -n` não os
  troca: mostre a diferença para o do Roblox e proponha juntar à mão. As regras de área que entram levam os
  números a partir do maior do arquivo mais um: a régua recusa número repetido.
- O `git add` do passo 7 leva também o `docs/regras-de-area.md`.

## 6. Registrar e ligar

```bash
KIT=$(cd "${CLAUDE_SKILL_DIR}/../../.." && pwd)
python3 "$KIT/.claude/golem.py" registrar "<pasta>" --nome "<nome>"   # e --roblox, --terceiros, se for
```

No Windows, `python` ou `py -3` no lugar de `python3`. Ele põe o projeto no `projetos.md` do
central, liga o plugin no `.claude/settings.local.json` do projeto e tira esse arquivo do git dele.
Rodado de novo, não duplica nada; com o `--roblox` ou o `--terceiros`, marca o projeto, e sem eles
não desmarca (desmarcar é à mão, no `projetos.md`). Se ele disser `ERRO`, mostre a mensagem ao
usuário: nada foi escrito.

**Depois do `registrar`, grave as respostas das perguntas 4 e 7**, as que foram feitas, no fim do
`golem.toml` do central, uma linha cada: `projetos_para_terceiros` e `emojis`. Se a última linha do
arquivo não termina em quebra de linha, ponha a quebra antes.

## 7. O índice das lições e a configuração

```bash
KIT=$(cd "${CLAUDE_SKILL_DIR}/../../.." && pwd)
cd "<pasta>"
git add docs/licoes                          # a régua só indexa as lições que o git conhece
[ -f docs/regras-de-area.md ] && git add docs/regras-de-area.md
python3 "$KIT/.claude/regua.py" --gerar      # escreve .claude/indice/licoes.yaml
python3 "$KIT/.claude/regua.py" --conferir
python3 "$KIT/.claude/golem.py" aplicar      # o bloco "Como o Golem trabalha aqui", do central
```

Se a resposta da pergunta 7 acabou de ser gravada e o registro já tinha outros projetos, rode
`aplicar --todos` no lugar do `aplicar`: a escolha passa a valer neles também. Guarde a saída: ela diz o
`AGENTS.md` de quais projetos mudou.

A última linha do índice é `total:` com o número de lições de `docs/licoes/` (fora o `README.md`).
Se o `--gerar` recusar porque nenhuma lição está no git, faltou o `git add`.

**Sem Python:** faça à mão o que o `registrar` faz:
- no `.claude/settings.local.json` do projeto, junte `"golem@golem": true` ao `enabledPlugins`
  (crie o arquivo, com `{"enabledPlugins": {"golem@golem": true}}`, se não existir; se existir,
  guarde o resto);
- acrescente `.claude/settings.local.json` ao `.gitignore` do projeto;
- no fim do `projetos.md` do central, uma linha `| <nome> | <pasta> | <data> | não | não |`, sempre
  com as cinco células, com a data no formato `AAAA-MM-DD`: a quarta é `sim` se o projeto é para
  terceiros, e a quinta é `sim` se ele é um jogo do Roblox. Sem o `projetos.md`, crie-o antes com o
  cabeçalho `| Projeto | Pasta | Registrado em | Para terceiros | Roblox |` e a linha
  `|---|---|---|---|---|`. Com o projeto já no registro, não acrescente outra linha: troque a
  célula da linha que existe (a quinta, `sim`, no "sim" da pergunta 3 da conferência);
- grave no `golem.toml` do central as respostas das perguntas 4 e 7, como no passo 6.

Pule o índice e o `aplicar`, e diga ao usuário que pulou: o bloco do `AGENTS.md` fica com a receita
`economico` do modelo até o `aplicar` rodar, e as escolhas do central (os emojis, os riscos) só chegam
aos projetos com ele. A dos riscos tem um atalho sem Python: pedir "configurar o Golem" numa conversa aberta
no projeto, que troca a linha dela à mão.

## 8. Fechar

Comece a mensagem pela linha da etapa. Mostre a árvore criada no projeto, o que foi
preenchido e o que ficou como `<< a preencher >>`.

Diga o que mudou no Golem central, com o caminho inteiro de cada arquivo:

- a linha do projeto no `projetos.md`; para tirá-lo do registro, ela se apaga à mão;
- cada linha nova do `golem.toml`, em palavras simples (as respostas com marcadores ou só texto; se
  você faz projetos para outras pessoas), e como mudar: a dos emojis, pedindo "configurar o Golem"; a
  de terceiros, trocando a linha à mão. O central fica, normalmente, fora do git: não diga "volte
  pelo git".

Se o `aplicar --todos` rodou, diga também de quais outros projetos o `AGENTS.md` mudou, com o caminho, e
que o commit em cada um é do usuário.

Depois:

- **Abra uma sessão nova do Claude Code na pasta do projeto** (`<pasta>`). Na primeira vez, ele
  pergunta se você confia na pasta: aceite, e só então o Golem liga ali.
- Lá, o próximo passo é a skill `constituicao`.
- Uma linha: "Lá, 'configurar o Golem' também define se ele avisa ou pergunta antes de um pedido com risco,
  e grava os seus limites, como 'não apagar arquivo sem me perguntar'."
- **Se o projeto já tem código**, uma linha: "Lá, você também pode pedir 'aprenda o meu estilo' (a skill
  `estilo`) e 'monte o catálogo' do que já dá para reaproveitar (a skill `catalogo`)."
- **Num jogo do Roblox**, antes da primeira fase: a seção 1 do `$KIT/docs/guia-roblox.md`
  (preparar o Studio), que é com as mãos do usuário no Studio. O executor de testes está em
  `$KIT/templates/roblox/Executor.luau`: ao pedir ao agente que o ponha no place, diga onde ele
  está. Escreva os dois caminhos por extenso, com a pasta do kit.
- O commit no projeto é do usuário.

Termine com o fecho (Resumo, O que você faz agora, Worktree, Espera; formato em
`${CLAUDE_SKILL_DIR}/../../../docs/operacao-das-conversas.md`: o central não tem esse arquivo).

## 9. Na cópia (o kit dentro do projeto)

Com o kit copiado na `.claude/` do projeto (o caminho do Codex), o projeto é a própria raiz:

1. É repositório git? Se não, pergunte antes de rodar `git init`. Projeto que já tem código: a
   constituição descreve o que existe.
2. Crie só o que falta, como no passo 4, com o `KIT` sendo a pasta do kit de onde a `.claude/` veio
   (se a `templates/` não estiver no projeto, pergunte ao usuário o caminho do kit), mas com
   **todas** as lições do kit: `cp -n "$KIT"/docs/licoes/*.md docs/licoes/`, sem o laço que deixa
   de fora as do Roblox. Na cópia, o `validador.md`, o gancho e, quando copiado, o guia do
   Roblox estão no projeto, e as lições do Roblox chegam por eles. A cópia não pergunta pelo Roblox: quem faz um jogo nela segue a seção 2
   do `docs/guia-roblox.md` do kit.
   Com o `WORKFLOW.md` copiado, leia a seção da etapa ("A etapa", acima), se ela ainda não saiu.
3. Rode a régua e o `aplicar` como no passo 7, na raiz do projeto, pelo `.claude/` dele.
4. Se o projeto usa o Codex, rode também `python3 "$KIT/.claude/instalar_codex.py"`: ele gera
   `.agents/skills/`, `.codex/agents/` e `.codex/hooks.json` (detalhe no `README.md` do kit, "Usando
   com o Codex").
5. Avise que skill nova só aparece numa sessão nova, e que "configurar o Golem" pergunta a receita, se
   as respostas trazem emojis, o que fazer diante de um risco e que limites deixar combinados (a cópia
   não pergunta aqui). Feche como no passo 8, sem a parte do central.

O `AGENTS.md` precisa conter a ordem de leitura das specs, os comandos reais do projeto, as
convenções e as regras. Preencha os comandos lendo `package.json`, `Makefile`, `pyproject.toml` ou
equivalente. Não invente comando: se não achar, pergunte.

## Restrições

- Nunca sobrescrever arquivo existente sem mostrar o diff e pedir confirmação.
- Nunca escrever um `CLAUDE.md` no central: a documentação diz que ele subiria para os projetos de
  `projetos/` (nas rodadas da fase 3 não subiu, mas sem ele não há dúvida).
- Não criar `specs/mission.md` vazio: documento vazio dá falsa sensação de spec pronta.
- Não commitar nada sem o usuário pedir.
