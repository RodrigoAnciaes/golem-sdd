---
name: validar-fase
description: Percorre o validation.md da fase com evidência real, atualiza changelog e roadmap, e fecha a fase com PR e merge (pelo PEDIDO → LIBERADO com a conversa gerente) quando tudo passa. Use quando o usuário disser "validar a fase", "rodar a validação", "podemos fechar a fase?", "fechar e mergear" ou invocar /validar-fase.
license: "MIT. © 2026 Rodrigo Anciães Patelli. Golem SDD, https://github.com/RodrigoAnciaes/golem-sdd (texto em .claude/LICENSE)"
---

# Validar e fechar a fase

**Lê:** `specs/AAAA-MM-DD-<fase>/validation.md`, o código, e a saída real das suítes.
**Escreve:** as marcas no `validation.md`, o `CHANGELOG.md` e o `specs/roadmap.md`.
**Decide:** `[x]` **só com evidência**: comando e saída, nunca leitura do código. Item não
exercitado vira `[~]` com o motivo escrito; nunca `[x]` por analogia. Não fecha a fase com item
reprovado.

## A etapa

Antes de tudo, releia a seção desta etapa no `WORKFLOW.md` do kit, e só ela:

```bash
awk '/^## 5\./{d=1; print; next} /^## /{d=0} d' "${CLAUDE_SKILL_DIR}/../../../WORKFLOW.md"
```

Confira com ela o que você vai fazer: o que entra, o que sai e o que o usuário decide.

A **linha da etapa** é a que começa por `> Etapa 5 de 6`. Ela vai, copiada sem o `>`, em dois lugares: no
começo do texto da primeira pergunta com botões e na primeira linha de toda mensagem que termina o
turno. Nunca solta entre duas ferramentas: ali o texto não chega ao usuário.

## 1. Validação com evidência

Percorra `specs/AAAA-MM-DD-<<nome>>/validation.md` item por item.

- **Verificações automatizadas:** rode cada comando e **mostre a saída real**. Nada de "deve
  passar": cole o que apareceu, incluindo a contagem de testes.
- **Verificações manuais pelo `claude -p`:** rode-as você, numa pasta descartável fora do
  projeto, com uma cópia do head da fase, e cole da transcrição (a saída com
  `--output-format stream-json`, ou a sessão em `~/.claude/projects/`) o trecho que o critério
  pede. Rode as rodadas que o item diz, e não mais: cada uma é uma sessão inteira, no limite de uso
  do usuário, que ele aprovou junto com a spec. Item de comportamento do agente com uma rodada só:
  aponte isso ao usuário antes de rodar. Abrir o Claude num projeto, ver o que carregou (o plugin,
  as skills, os agentes, o que o gancho entregou), perguntar a ele e rodar uma skill de ponta a
  ponta são do `-p`, mesmo quando a spec os pôs "pelo usuário": não os passe a ele. Nesse caso,
  rode uma rodada (duas, se o item pede comportamento do agente) e escreva a troca no item: quem
  executou e quantas rodadas. A exceção é o critério que depende do que só o modo interativo faz,
  como a confiança na pasta, que libera o plugin de projeto: esse vai pela aba, abaixo.
  - No `-p` simples não há a ferramenta de pergunta: a pergunta da skill sai em texto, e se responde
    com `claude -p --resume <id da sessão> "<resposta>"`. Os botões também se provam sem o usuário: com
    `--input-format stream-json --output-format stream-json --verbose --permission-prompt-tool stdio`,
    a pergunta chega a um script, que a responde (lição `os-botoes-se-provam-no-claude-p-com-stdio`).
  - As permissões que o teste precisa vão na linha (`--allowedTools` ou `--permission-mode`).
  - O `-p` lê o `CLAUDE.md` global do usuário: não é uma máquina limpa. Registre isso no item
    quando o critério depende da configuração.
  - **A configuração isolada** (`CLAUDE_CONFIG_DIR` numa pasta nova) nasce sem login. O login vem
    do token de um ano que o usuário gera uma vez (`claude setup-token`) e guarda em
    `~/.golem/token-claude`, fora de todo repositório. Passe-o só ao processo do teste (sem
    `--bare`, que ignora o token):
    `CLAUDE_CODE_OAUTH_TOKEN="$(tr -d '\r\n' < ~/.golem/token-claude)" CLAUDE_CONFIG_DIR=<pasta> claude -p …`.
    Sem o `claude` no PATH, use o do app desktop, que fica em
    `%LOCALAPPDATA%\Claude-Data\<id>\claude-code\<versão>\<hash>\` (a pasta muda a cada versão):
    `cc=$(ls -t "$LOCALAPPDATA"/Claude-Data/*/claude-code/*/*/claude.exe | head -1)` e `"$cc" -p …`.
    "Não está no PATH" não é "não está instalado" (lição
    `sem-python-no-path-nao-e-maquina-sem-python`, item 4).
    Nunca o imprima (nem `echo`, nem a lista do ambiente), e não cole do `stream-json` trecho com
    a lista do ambiente da sessão filha. O `authMethod` igual a `oauth_token` no `claude auth
    status`, rodado do mesmo jeito, prova só que o token chegou ao processo e que nenhuma chave de
    API passou à frente: ele dá `oauth_token` até com um token errado. Um 401 "OAuth access token
    is invalid" na rodada quer dizer token vencido ou errado: peça ao usuário que o gere de novo.
    Nunca o ponha na variável de
    ambiente do usuário: ali ele passa à frente do login das sessões dele, e o login por token não
    abre o Remote Control nem traz os conectores do claude.ai (`code.claude.com/docs/en/iam`).
  - Com o arquivo do token, a rodada com login não pede um sim à parte: as rodadas vieram aprovadas
    com a spec. Sem o arquivo (`test -s ~/.golem/token-claude` falha), peça ao usuário que o crie
    uma vez, ou passe o item a ele. Quem cria é ele, no terminal dele e fora da conversa: o
    `claude setup-token` imprime o token na tela, e o token colado na conversa fica na transcrição.
    Você não roda o `setup-token` e não recebe o token. Os comandos que ele roda no PowerShell
    (o 5.1 do Windows ou o 7), achando o `claude` do app desktop (com o `claude` no PATH, basta
    `claude setup-token`):
    `$cc = Get-ChildItem "$env:LOCALAPPDATA\Claude-Data\*\claude-code\*\*\claude.exe" | Sort-Object LastWriteTime | Select-Object -Last 1 -ExpandProperty FullName; & $cc setup-token`
    e, depois,
    `New-Item -ItemType Directory -Force "$HOME\.golem" | Out-Null; $s = Read-Host "Cole o token" -AsSecureString; Set-Content -NoNewline -Encoding Ascii "$HOME\.golem\token-claude" ([Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)))`.
    No Git Bash: `mkdir -p ~/.golem && read -rsp 'Cole o token: ' t && echo && printf '%s' "$t" > ~/.golem/token-claude`.
  - O projeto de teste fica fora da pasta de rascunho da sessão (`…/claude/…/scratchpad`): dali o Claude
    Code não carrega o `CLAUDE.md`, e o agente age sem as regras do projeto. Rode com
    `--debug-file <arquivo>` e confira que ele não traz `not loading` para o `CLAUDE.md`.
  - Uma rodada não prova comportamento do agente: o critério de comportamento pede duas.
  - Sem o CLI do Claude Code (no Codex, por exemplo), o item vai ao usuário, como as verificações
    manuais pelo usuário.
- **O modo interativo** (o que o `-p` não mostra, como o diálogo de confiança na pasta): no app
  desktop do Claude, abra o Claude numa aba do terminal do app, pela ferramenta que roda um comando
  na aba, e leia a tela pela que lê o terminal. A tela é a prova: cole o trecho. Visto em
  2026-12-02, Claude Code 2.1.334:
  - O comando da aba não lê variável. Escreva, num script `.ps1` fora do repositório, a leitura do
    token de `~/.golem/token-claude` para `$env:CLAUDE_CODE_OAUTH_TOKEN` (a leitura, nunca o
    valor: `(Get-Content -Raw "$HOME\.golem\token-claude").Trim()`), o `$env:CLAUDE_CONFIG_DIR`
    e a chamada do `claude.exe`, e rode-o
    (`powershell -NoProfile -ExecutionPolicy Bypass -File <script>`).
  - Numa configuração isolada nova, a primeira tela é a escolha do tema, antes de tudo.
  - A aba não manda tecla a um programa aberto: só a tecla vai ao usuário. Diga qual, em que aba
    e o que ele vai ver; depois, leia a tela você. Feche a aba quando terminar.
  - Fora do app desktop, sem a aba, o item inteiro vai ao usuário.
- **Verificações manuais pelo usuário:** só o que precisa dos olhos ou das mãos dele (uma tela
  num editor, como o jogo no Studio do Roblox, ou a tecla no modo interativo). Antes de passar um
  item a ele, confira se o `-p` ou a aba do terminal o fazem. Comece pela linha da etapa, liste os
  passos e espere a confirmação dele. Você não marca item manual como pronto sozinho.
- **Casos de borda:** exercite-os de fato; se não houver como, diga que não foram cobertos.
- **Requisitos da constituição:** confira dependências contra `specs/tech-stack.md` e as convenções
  contra os arquivos de referência.
- **Correção de defeito:** o defeito reproduzido na `main` e ausente no head final da branch.

Falhou algo? Corrija, rode de novo, e só então siga. Item que não pôde ser verificado é reportado
como não verificado, nunca como aprovado.

## 2. Reconciliar spec e código

Antes de fechar, compare o que foi implementado com `requirements.md`:

- Divergência que veio para ficar → atualize a spec
- Divergência que foi engano → corrija o código
- Pergunta em aberto do `requirements.md` → responda ou mova para o roadmap

## 3. Registro

- `CHANGELOG.md` atualizado (skill `changelog`)
- Fase marcada `[x]` em `specs/roadmap.md`: a seção dela sai do corpo e vira uma linha na tabela de
  concluídas, com data e nome da branch
- Decisão cara de reverter tomada durante a fase vira ADR (skill `adr`)
- Hipótese refutada ou defeito que custou mais de uma rodada vira lição (skill `licao`)
- `python3 "${CLAUDE_SKILL_DIR}/../../regua.py" --conferir`: o índice das lições em dia. Índice desencontrado é defeito
  da fase, não detalhe de arrumação

## 4. Fechamento

Ordem: a revisão sobre o diff primeiro, conforme o bloco "Como o Golem trabalha aqui" do
`AGENTS.md` (o revisor, o validador e o guardião, cada um com `sempre`, `perguntar` ou `nunca`; o
caminho rápido e o guardião como a regra 11 os descreve; cada agente chamado com o modelo que o
bloco diz e pelo nome que a sessão lista, `golem:revisor` no plugin); a prova (a CI, ou a suíte rodada
localmente se a CI não roda) **uma vez**, no head final. Com o revisor uma vez por fase, a revisão
que a `implementar-fase` já fez sobre o diff da fase vale aqui, se nada mudou depois dela.

Só com tudo acima verde, e **só se o usuário pedir** o commit:

1. Commit só dos arquivos da fase (`git add <arquivos>`, nunca `git add -A`), push da branch e PR
   para a `main`.
2. **PEDIDO → LIBERADO.** Mande à conversa gerente (GER) `PEDIDO: merge do PR <pr>, head <sha>,
   base <sha>, prova: <a linha de resumo da suíte ou o CI no head>; <os vereditos da revisão>` e
   espere o `LIBERADO`. O formato e quem libera o quê estão em `docs/operacao-das-conversas.md`.
   Sem GER no projeto, o usuário faz esse papel. O merge de nível 3 (repositório de terceiros,
   produção, o que o `AGENTS.md` listar) espera também a palavra do usuário nesta conversa.
3. **Conferir e mergear em chamadas separadas.** Numa chamada, `git ls-remote origin` e
   `gh pr view <pr> --json headRefOid`: leia os shas e compare com os do LIBERADO. Só então, **em
   outra chamada**, `gh pr merge <pr> --squash --match-head-commit <sha>` (ou o método que o
   `AGENTS.md` define). Encadeado no mesmo comando, o merge roda antes de alguém ler o sha.
   `--match-head-commit` prende o head, não a base: se a `main` andou desde a prova, pare e avise
   a GER.
4. Depois do PEDIDO, não empurre mais commits na branch sem avisar a GER.
5. O sha do merge só vai à mensagem **depois** de lido na saída do `git log` ou do `gh`.

**Sem remoto** (`git remote` vazio): não há PR, push, GER que confira nem `--match-head-commit`. O
merge é local, na `main`, e é **nível 3**: quem o faz é o usuário. Entregue a ele o
`git log --oneline main..fase-N-nome`, a prova no head da branch e o comando
(`git switch main && git merge --no-ff fase-N-nome`), e espere ele dizer que mergeou.

## Restrições

- Nunca marcar item como aprovado sem evidência
- Nunca fazer merge com validação incompleta, mesmo que "falte pouco"
- Nunca `git merge` local na `main` (sem remoto, ele é do usuário, acima), reescrever histórico
  nem forçar push
- Depois do merge, confirme que a `main` continua verde
- Comece a mensagem final pela linha da etapa e termine com o fecho do projeto (Resumo, O que você faz agora, Worktree, Espera)
