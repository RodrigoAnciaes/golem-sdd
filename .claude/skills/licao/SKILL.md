---
name: licao
description: Oferece ao usuário guardar uma armadilha técnica ou erro de diagnóstico e, com o sim, registra a lição em docs/licoes/, no formato do projeto, e regera o índice das lições. Use quando uma hipótese sua foi refutada por evidência, uma premissa do projeto se revelou falsa, um defeito custou mais de uma rodada para diagnosticar, ou o usuário corrigiu um entendimento seu — e também quando ele disser "registre essa lição", "isso vale uma lição" ou invocar /licao.
license: "MIT. © 2026 Rodrigo Anciães Patelli. Golem SDD, https://github.com/RodrigoAnciaes/golem-sdd (texto em .claude/LICENSE)"
---

# Registrar uma lição

**Lê:** `docs/licoes/` (para não duplicar) e `docs/licoes/README.md` (o formato).
**Escreve:** `docs/licoes/<id>.md`; **e obrigatoriamente** `.claude/indice/licoes.yaml`, pelo
`--gerar`. Lição fora do índice chega pelo gancho só lida do Markdown, com o aviso de índice
defasado em toda sessão. Se a lição implicar ação obrigatória, escreve também a regra: no
`AGENTS.md`, se ela vale para toda tarefa; no `docs/regras-de-area.md`, se ela só muda a decisão de
quem mexe numa área (passo 3). No Golem central, com o ok do usuário, uma cópia da lição, sem nada
do projeto, no acervo geral (`~/Golem/docs/licoes/`), pelo `golem.py subir` (passo 7), que regera
o índice do geral e grava a subida no `subidas.txt` do central.
**Decide:** se é lição mesmo: os quatro motivos abaixo, e nada além deles. E, no Golem central, se
a lição parece valer para qualquer projeto, para oferecer a cópia; quem decide se ela vai é o usuário.

## Antes de escrever: isto é mesmo uma lição?

Responda **"o que se achava"** em uma frase. Se não conseguir, **pare**: não é lição, é
documentação, e o lugar é outro (`AGENTS.md`, `docs/adr/`, `specs/` ou o `CHANGELOG.md`; a tabela
está em `docs/licoes/README.md`).

Os quatro motivos, e só eles:

1. uma **hipótese foi refutada por evidência**;
2. uma **premissa do projeto se revelou falsa**;
3. um **defeito custou mais de uma rodada** para diagnosticar;
4. o **usuário corrigiu** um entendimento seu.

Escrever demais estraga o acervo. Na dúvida, não escreva.

## Oferecer, antes de guardar

É lição? Pergunte antes de escrever qualquer arquivo, com botões (onde não houver, em texto numerado). O
caso vai no texto da própria pergunta, em palavras simples, sem nome de arquivo nem termo que o usuário
não conheça:

- **"Aprendi uma coisa: <o que se achava>, e na verdade <o que é>. Guardo como lição, para não repetir?"**
  - "Guardar (Recomendado)";
  - "Não guardar".

A oferta vai no fim da parte ou do turno, e não para o trabalho no meio. Com o "Não guardar", nada se
escreve, e o mesmo caso não se oferece de novo.

**Registre direto, sem a pergunta, em dois casos:** o usuário já pediu a lição; ou o projeto trabalha com os
papéis (o bloco "Como o Golem trabalha aqui" do `AGENTS.md` diz "Conversas: os papéis de
`docs/operacao-das-conversas.md`").

## 1. Conferir se já existe

```bash
grep -ril "<palavra-chave do assunto>" docs/licoes/
KIT=$(cd "${CLAUDE_SKILL_DIR}/../../.." && pwd)
raiz=$(cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" && pwd)
if [ -f "$KIT/.claude-plugin/plugin.json" ] && [ "$KIT" != "$raiz" ]; then   # o Golem central
    grep -ril "<palavra-chave do assunto>" "${GOLEM_CENTRAL:-$HOME/Golem}/docs/licoes/" 2>/dev/null
fi
```

Se existir uma lição próxima, **atualize-a** em vez de criar outra: acrescente a nova evidência e a
data. Duas lições sobre a mesma armadilha valem menos que uma. Se a próxima é do acervo geral (a
segunda busca, no Golem central), escreva a lição deste projeto com o mesmo nome de arquivo dela e,
no passo 7, a versão geral atualizada sobe com o `--substituir`, em vez de nascer outra.

## 2. Escrever `docs/licoes/<id>.md`

O formato que vale é o de `docs/licoes/README.md`. O esqueleto típico:

```yaml
---
id: kebab-case-curto-e-descritivo     # igual ao nome do arquivo
data: AAAA-MM-DD
area: <uma das áreas listadas no README>
tipo: premissa-falsa | armadilha | erro-de-diagnostico | custo-escondido
custo: "uma linha: tempo, rodada, deploy, dinheiro"
gatilho: "o caso, numa linha: o que aconteceu, em palavras simples"
refs:                                 # entre aspas simples, como os gatilhos
  - 'caminho/do/arquivo.py:123 `def a_funcao_citada`'
gatilhos:                             # opcional: em que ação o gancho entrega
  - '\bpytest\b'
---

**O que se achava:** duas a quatro linhas.

**O que é:** duas a quatro linhas, com a evidência: número medido, saída real, linha de código.

**Como perceber da próxima vez:** o sinal observável.
```

Regras de escrita:

- **`refs` com linha e âncora**, sempre que houver código: o caminho, a linha e, entre crases, um
  trecho que está naquela linha (`` agenda.py:142 `def horarios_livres` ``). A régua confere que o
  trecho continua na linha citada e, quando ele muda de lugar, avisa a linha nova. `agenda.py` não
  ajuda; `agenda.py:142` sem o trecho a régua não confere. Ponha o item entre aspas simples: sem
  elas, um ` #` na âncora (o tamanho de uma tabela no Luau, um comentário) corta o item. A aspa
  simples dentro da âncora vai dobrada (`print(''oi'')`); sem isso, a régua não lê a ref e avisa.
  A ref em prosa (sem caminho no começo) vale, e a régua a pula; o caminho de um script do place
  do Roblox (`game.ServerScriptService.…`) também, porque a régua não lê o place do Roblox. No
  repositório do kit, toda lição leva também `origem: kit`, logo abaixo do `tipo:` (um teste
  confere); no projeto, nenhuma.
- **Evidência, não impressão.** "Ficou lento" não; "a busca de horários foi de 120 ms para 3,1 s
  com 10 mil consultas no banco" sim.
- **"Como perceber" é a seção que vale.** Um sinal observável, não um conselho. "Tome cuidado com
  fuso horário" não serve; "se a consulta marcada aparece uma hora adiantada só nas datas depois
  da mudança de horário, o servidor está gravando em hora local" serve.
- **Vocabulário controlado** de `area` e `tipo`: use os valores do README. Valor novo exige
  atualizar o `docs/licoes/README.md` e o `AREAS_VALIDAS` ou o `TIPOS_VALIDOS` da régua
  (`${CLAUDE_SKILL_DIR}/../../regua.py`) no mesmo commit. No Golem central, a régua é do kit: o
  valor novo vira um pedido ao kit.

### `gatilho:` e `gatilhos:` são campos diferentes

Os nomes se parecem; o papel não.

- **`gatilho:`** (singular, obrigatório na prática): o **caso**, em prosa: o que aconteceu, e em que
  circunstância. O gancho o entrega com a lição, para o agente contá-lo ao usuário ("Da outra vez, …; por
  isso, …"). Escreva-o numa linha, em palavras que ele entenda sem abrir a lição: "o total da venda saiu
  sem o desconto, porque a função já arredondava", e não "chamar calc_total() duas vezes".
- **`gatilhos:`** (plural, opcional): a lista de **expressões regulares** que dizem **em que ação**
  o gancho entrega a lição. Cada uma é testada, sem diferenciar maiúsculas, contra o caminho do
  arquivo que o agente vai editar e contra o comando que ele vai rodar; basta uma casar. Sem
  `gatilhos:`, a lição chega por área (toda ação que toca a `area` dela). Com eles, chega só
  quando um casa, e na frente das outras.
  - Lista em bloco, um item por linha, **entre aspas simples** (`  - '\bgit\s+push\b'`): entre
    aspas duplas, `\b` vira outro caractere e a regex nunca casa (a régua acusa).
  - **O gatilho casa com a ação, não com a ferramenta:** com a ação em que o erro acontece, e não
    com a ferramenta que o revelou. `\bgit\s+push\b`, não `git`. Antes de gravar, pense em três
    ações comuns que **não** deveriam receber a lição e confira que nenhuma casa.
  - O detalhe está em `docs/licoes/README.md`, "`gatilhos:` — em que ação a lição chega".

E nenhum dos dois é um dos **quatro motivos** (o que justifica escrever a lição, acima): os motivos
decidem **se** a lição existe; o `gatilho:` conta **o que** aconteceu; os `gatilhos:` decidem
**quando** ela chega.

## 3. Propagar, se for o caso

- **Implica ação obrigatória daqui para frente?** Escreva a regra, curta e imperativa,
  **citando** a lição. A regra manda; a lição explica. Ela vai a um de dois lugares:
  - **vale para toda tarefa** → o `AGENTS.md`, que entra inteiro em toda conversa;
  - **só muda a decisão de quem mexe numa área** → o `docs/regras-de-area.md`. O gancho o
    entrega regra a regra: cada uma inteira, sem a introdução do arquivo, uma vez por sessão, a
    quem toca uma das áreas dela. **Cada regra se basta:** o que a introdução disser não chega com
    ela (lição `a-regra-de-area-chega-sem-a-introducao-do-arquivo`). O formato é o que o gancho
    lê: um título `## Regra N — Título`, com travessão (—), e a linha `areas:` logo abaixo, com
    áreas do README:

    ```markdown
    ## Regra 3 — Título curto do que fazer
    areas: codigo

    O que fazer e por quê, citando a lição (`docs/licoes/<id>.md`).
    ```

    O número é o maior do arquivo mais um: de duas regras com o mesmo número, o gancho só entrega uma
    por sessão (a régua acusa), e o de uma regra que saiu não chega a quem já a recebeu. A linha
    `tipo: gosto`, logo abaixo da `areas:`, é só das regras de estilo que o usuário aprovou, e quem as grava
    é a skill `estilo`. A regra que vem de uma lição não a leva.

    Se o arquivo não existe, crie-o com um título e uma linha que diga, a quem o abre, o que ele é
    ("as regras que só valem para quem mexe numa área; o gancho entrega cada uma a quem a toca").
    Essa linha não chega a quem age. A régua confere o formato no `--gerar` e no `--conferir`.

  O `AGENTS.md` tem teto de palavras (`agents_teto`, no `golem.toml`), e a régua avisa quando ele
  passa.
- **Contradiz uma spec ou um ADR?** Diga ao usuário. Não corrija spec fechada por conta própria.
- **É um limite que o usuário deu** ("nunca apague sem me perguntar")? Não é lição: ofereça gravá-lo nos
  "Combinados" do `AGENTS.md`. O gosto de código vai à skill `estilo`; outra preferência e o estado do
  projeto, à memória do agente.

## 4. Regerar o índice: sem isto o gancho avisa em toda sessão

**Primeiro o `git add` da lição, depois o `--gerar`.** Se o índice só vê o que o git rastreia, sem o
`git add` a lição fica de fora sem erro nenhum.

```bash
git add docs/licoes/<id>.md        # e o AGENTS.md ou o docs/regras-de-area.md, se o passo 3 mudou
python3 "${CLAUDE_SKILL_DIR}/../../regua.py" --gerar      # no Windows, python ou py -3
python3 "${CLAUDE_SKILL_DIR}/../../regua.py" --conferir
```

**Não é opcional.** O gancho, que entrega as lições a cada ação, lê `.claude/indice/licoes.yaml`
e confere, pelos nomes da pasta, se falta lição nele. A que falta chega lida do Markdown, mas com o
aviso "índice defasado" em toda sessão de todo agente, até o índice ser regerado com ela.

Se o comando recusar o arquivo (id fora de `[a-z0-9-]`, id diferente do nome do arquivo), o
problema está no frontmatter, não no comando.

No Golem central, a régua avisa também quando esta lição já foi copiada ao acervo geral e mudou
desde então (`AVISO <id>: a lição deste projeto mudou desde a subida ao acervo geral`, ou a versão
geral mudou, ou sumiu). Guarde o aviso: ele vai dentro da primeira pergunta do passo 7 ("A cópia
desta lição no acervo geral ficou para trás"), e não num texto à parte.

**Sem Python nesta máquina** (nenhum Python 3.8+ que rode, conferido como na skill `diagnostico`):
pule o `--gerar` e o `--conferir` e diga ao usuário que pulou. A lição já vale para quem a busca
em `docs/licoes/`; o índice fica defasado até alguém rodar a régua numa máquina com Python, e esse
alguém faz o commit do índice (a skill `diagnostico` confere o índice quando acha o Python).

## 5. Provar que a lição chega

O índice em dia não prova que o gancho entrega a lição na ação certa. Rode o gancho com a ação
que **deve** recebê-la (o caminho ou o comando que o `gatilhos:` descreve, ou um da área) e
procure o id na saída:

```bash
echo '{"tool_input":{"file_path":"<caminho da ação>"}}' | sh "${CLAUDE_SKILL_DIR}/../../hooks/gancho.sh" | grep -o '\*\*<id>\*\*'
echo '{"tool_input":{"command":"<comando da ação>"}}' | sh "${CLAUDE_SKILL_DIR}/../../hooks/gancho.sh" | grep -o '\*\*<id>\*\*'
```

- O id tem de sair. Se não sair, o gatilho não alcança a ação em que o erro acontece: corrija os
  `gatilhos:` (ou a `area`), regere o índice e rode de novo. Se a saída traz outras lições e não
  esta, pode ser o teto de lições por ação (`gancho_teto`, no `${CLAUDE_SKILL_DIR}/../../../docs/guia-configuracao.md`): a que
  casa por `gatilhos:` vem antes das que vêm só pela área.
- Com `gatilhos:`, rode também as três ações comuns que **não** devem receber a lição (o passo
  2): nenhuma deve trazer o id. Sem eles, a lição chega em toda ação da área, por desenho.
- Sem Python, ou com o gancho desligado, pule este passo e diga ao usuário que pulou.

**Com os papéis** (o bloco "Como o Golem trabalha aqui" do `AGENTS.md` diz "Conversas: os papéis
de `docs/operacao-das-conversas.md`"), avise a conversa de método (MET) numa linha: o id da
lição, o commit ou o PR, e a regra que mudou junto ou "nenhuma regra mudou".
A MET confere a saúde do acervo (duplicatas, gatilhos, a regra que a lição pede). Sem MET aberta,
o aviso vai à conversa gerente. A própria MET, quando registra, não se avisa.

## 6. Fechar

Commit em português, com a lição no corpo da mensagem **e o `licoes.yaml` regerado junto**: os dois
no mesmo commit, senão o índice chega defasado na `main`. A regra do passo 3 (no `AGENTS.md` ou no
`docs/regras-de-area.md`) vai no mesmo commit. Sem Python, o commit leva só a lição, e a
mensagem diz que o índice ficou para depois. Se a lição nasceu de uma correção do
usuário, **cite a frase dele**: é o que torna o registro verificável depois.

A mensagem ao usuário é a do passo 8, depois do passo 7.

## 7. Oferecer o acervo geral (só no Golem central)

No Golem central, o acervo geral (`~/Golem/docs/licoes/`) é lido pelo gancho em **todos** os projetos
do usuário. Uma lição que vale para qualquer projeto pode ir para lá, como cópia: a deste projeto fica
como está.

**Quando o passo aparece.** Veja o modo e a marca do projeto:

```bash
python3 "${CLAUDE_SKILL_DIR}/../../golem.py" onde     # no Windows, python ou py -3
```

- **Modo cópia** (o kit dentro do projeto, o Codex, o repositório do kit), ou o projeto **fora do
  registro**: pule o passo, sem dizer nada.
- **`para terceiros: sim`** (um estúdio ou outra pessoa): pule o passo e diga em uma linha que nada
  deste projeto vai ao acervo geral, porque ele é feito para outra pessoa.
- **`para terceiros: não`**: julgue pelo que a lição ensina. A armadilha da ferramenta ou da API
  que todo projeto usa (o Git Bash que troca o `/c`) **parece valer para qualquer projeto**: siga.
  A que só existe por causa deste projeto (a chave do save dele, um NPC dele) não parece: diga em
  uma linha que ela fica só aqui, e por quê. **Na dúvida, pergunte**: uma pergunta a mais não
  atrapalha, desde que deixe óbvio o que se decide.
- **A armadilha de uma plataforma** (num jogo do Roblox, com `roblox: sim` no `onde`: o `DataStore`
  sem `pcall`) vale para os projetos daquela plataforma, mas o acervo geral chega a **todos** os
  projetos do usuário, também aos que não são dela. Não a dê por geral: pergunte, e diga isso no
  texto da primeira pergunta ("o acervo geral chega também aos seus projetos que não são do
  Roblox"), sem o "(Recomendado)" na cópia.

**A primeira pergunta**, com botões (no Claude Code, a ferramenta de pergunta; onde não houver
botões, em texto numerado). Ela diz o que é o acervo geral, porque quem a lê pode não saber:

- **"Esta lição parece valer para qualquer projeto seu. Copio para o acervo geral?"**, com, no texto
  da pergunta: "O acervo geral fica no Golem central, e todos os seus projetos o leem. Vai uma cópia,
  sem nada deste projeto (nem o nome, nem as pastas, nem os arquivos); a lição deste projeto fica como
  está."
  - "Copiar ao acervo geral (Recomendado)";
  - "Fica só neste projeto".
- **Com o `AVISO` de divergência do passo 4** (a lição já tem cópia no acervo geral), a primeira
  pergunta é outra: **"A cópia desta lição no acervo geral ficou para trás. Atualizo a cópia?"**,
  com o aviso inteiro no texto da pergunta ("Atualizar a cópia (Recomendado)" e "Deixar como
  está").

**Com o sim, reescreva** a lição sem nada do projeto: o nome do projeto, as pastas, os arquivos
dele, as chaves do save, os nomes de NPC e de itens e, num jogo do Roblox, os scripts do place. As
`refs:` que apontam arquivos do projeto ou scripts do place do Roblox saem ou viram prosa ("o
`DataStore` de um placar"). A ref a um arquivo do kit
fica. O `id` e o nome do arquivo ficam os da lição deste projeto. Quando a cópia geral já existe (a
divergência, ou o passo 1 achou a geral), parta da versão geral de hoje
(`${GOLEM_CENTRAL:-$HOME/Golem}/docs/licoes/<id>.md`) e junte a ela a evidência nova: outro projeto
pode ter acrescentado algo que esta lição não tem.

**A segunda pergunta** traz o texto reescrito **inteiro dentro dela**, e não num texto à parte
antes dela, que se perde (lição `o-aviso-entre-duas-perguntas-fica-no-raciocinio`):

- **"Gravo no acervo geral assim?"**, com o texto todo, e as opções "Gravar no acervo geral" e "Não
  gravar".

**Com o segundo sim**, grave o texto numa pasta temporária, com o mesmo nome de arquivo da lição, e
suba. São três chamadas, porque o Bash não guarda variáveis de uma para a outra:

1. Crie a pasta e leia o caminho absoluto dela (no Windows, na forma `C:/...`). Os parênteses
   deixam a pasta corrente no projeto: o `subir` roda dali.

   ```bash
   (cd "$(mktemp -d)" && { pwd -W 2>/dev/null || pwd; })
   ```

2. Escreva ali, pela ferramenta de escrita, `<a pasta>/<id>.md` com o texto aprovado.
3. Suba, com o caminho por extenso (e o `--substituir`, se a cópia geral já existe):

   ```bash
   python3 "${CLAUDE_SKILL_DIR}/../../golem.py" subir "<a pasta>/<id>.md"
   ```

- **`ERRO` pelo nome do projeto ou da pasta** ("o texto cita '<nome>'", ou dois nomes): o nome pode
  ser uma palavra comum (o projeto "Obby" e uma lição sobre obbies). Pergunte com botões, com todos
  os nomes que o `ERRO` cita: **"O texto cita '<nome>', o nome deste projeto ou da pasta dele. Ali é
  a palavra comum, e não o seu projeto?"** ("Sim, é a palavra comum" e "Não, é o projeto:
  reescrever"). Com o sim, rode o mesmo `subir` com o `--palavra-comum`. Com o não, reescreva o
  trecho e volte à segunda pergunta.
- **`ERRO` por outro motivo do texto** (o caminho da pasta, uma ref a um arquivo do projeto, o
  frontmatter que a régua recusa): corrija o texto e volte à segunda pergunta.
- **`ERRO` porque o id já está no acervo geral:** pergunte se troca, com a versão geral que existe
  **inteira dentro da pergunta**, e não num texto à parte ("Trocar pela nova" e "Manter a que
  existe"); com o sim, rode com o `--substituir`.
- **Outro `ERRO`** (o arquivo que não existe, a régua que não regerou o índice do geral): mostre a
  mensagem ao usuário, que já diz a saída.

**A prova:** o índice do acervo geral traz o id, e a régua deste projeto não avisa divergência dele.
Aqui o gancho entrega a lição deste projeto, e não a geral (a de mesmo id vence), então a prova é esta:

```bash
grep -n "^  <id>:" "${GOLEM_CENTRAL:-$HOME/Golem}/.claude/indice/licoes.yaml"
python3 "${CLAUDE_SKILL_DIR}/../../regua.py" --conferir
```

O que fica no central não entra no commit do projeto: o central fica, normalmente, fora do git.

## 8. Contar ao usuário

Na mensagem final, diga:

- o link da lição, com o caminho como texto (`[docs/licoes/<id>.md](docs/licoes/<id>.md)`), e uma linha
  do que ela ensina;
- se nasceu uma regra, o texto dela e o link do arquivo; se uma lição ou uma regra que já existia mudou,
  o antes e o depois;
- se ela foi ao acervo geral, o caminho inteiro da cópia e, se a cópia já existia, o antes e o depois;
- como desfazer: basta ele pedir "desfaça essa lição".

**Desfazer é voltar tudo o que esta lição gravou**, com o ok do usuário:

- antes do commit, a lição sai do disco e do stage (`git rm --cached`), ou volta ao texto de antes, se já
  existia; a regra que nasceu ou mudou com ela volta também; e o índice se regera. Depois do commit,
  reverta-o;
- a cópia do acervo geral não está no git do projeto: apague-a, ou devolva a ela o texto de antes. A
  linha desta lição e deste projeto no `.claude/indice/subidas.txt` do central sai, ou volta à de
  antes: sem isso, a régua acusa divergência na lição que voltou. Depois, regere o índice do central
  (`cd "${GOLEM_CENTRAL:-$HOME/Golem}" && python3 "${CLAUDE_SKILL_DIR}/../../regua.py" --gerar`).

## Restrições

- Nada de segredo, token, identificador interno, endereço de e-mail, hostname de cliente ou
  conteúdo de documento de cliente.
- Nunca registre como lição algo que você não verificou. Suspeita não confirmada vira pendência no
  roadmap, não lição.
- Não reescreva lição antiga para parecer que já se sabia. O acervo vale pelo registro honesto do
  erro.
