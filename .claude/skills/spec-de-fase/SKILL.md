---
name: spec-de-fase
description: Inicia a próxima fase do roadmap — encontra a fase pendente em specs/roadmap.md, cria a branch, entrevista o usuário sobre escopo, decisões e contexto e escreve specs/AAAA-MM-DD-nome/ com requirements.md, plan.md e validation.md. Use quando o usuário disser "próxima fase", "especificar a fase", "spec de feature", "vamos começar a fase X" ou invocar /spec-de-fase.
license: "MIT. © 2026 Rodrigo Anciães Patelli. Golem SDD, https://github.com/RodrigoAnciaes/golem-sdd (texto em .claude/LICENSE)"
---

# Spec de fase

**Lê:** `specs/roadmap.md` (a próxima pendente), `specs/mission.md`, `specs/tech-stack.md` e as
specs das fases anteriores.
**Escreve:** `specs/AAAA-MM-DD-<nome>/` com `requirements.md`, `plan.md` e `validation.md`; e cria
a branch da fase.
**Decide:** **entrevista antes de escrever.** Fase pequena usa o formato curto do `AGENTS.md`, se
ele existir, em vez de improvisar uma "spec enxuta".

## A etapa

Antes de tudo, releia a seção desta etapa no `WORKFLOW.md` do kit, e só ela:

```bash
awk '/^## 2\./{d=1; print; next} /^## /{d=0} d' "${CLAUDE_SKILL_DIR}/../../../WORKFLOW.md"
```

Confira com ela o que você vai fazer: o que entra, o que sai e o que o usuário decide.

A **linha da etapa** é a que começa por `> Etapa 2 de 6`. Ela vai, copiada sem o `>`, em dois lugares: no
começo do texto da primeira pergunta com botões e na primeira linha de toda mensagem que termina o
turno. Nunca solta entre duas ferramentas: ali o texto não chega ao usuário.

## Arquivos de referência

| Ao fazer | Leia |
|---|---|
| a entrevista (passo 3) | `references/entrevista.md` |
| escrever `validation.md` (passo 5) | `references/validacao.md` |

## Fluxo

### 1. Achar a fase

```bash
grep -n "^## Fase" specs/roadmap.md     # a ordem da fila é a ordem das seções
ls specs/                               # quais fases já têm pasta de spec
```

Cada fase é uma seção `## Fase N: Nome`, com a marca `[ ]`, `[~]` ou `[x]` no título. A próxima é
a primeira seção marcada `[ ]` que ainda não tem pasta em `specs/`. O `[ ]` também marca itens
soltos dentro das seções: não confunda item com fase. Havendo ambiguidade, confirme com o usuário.
Derive do nome da fase o nome em kebab-case.

### 2. Criar a branch

O nome é `fase-<<N>>-<<nome-kebab>>` (ex.: `fase-3-horarios-livres`). Primeiro, veja se há remoto:

```bash
git remote
```

- **Com remoto** (a saída traz `origin`): crie a partir da `origin/main`, sem trocar para a `main`.
  Num worktree, a `main` já está aberta na pasta principal e o `git checkout main` falha.

  ```bash
  git fetch origin && git switch -c fase-<<N>>-<<nome-kebab>> origin/main
  ```

- **Sem remoto** (a saída vem vazia): crie a partir da branch atual.

  ```bash
  git switch -c fase-<<N>>-<<nome-kebab>>
  ```

Se várias conversas trabalham em paralelo, confira antes que o número da fase está livre (roadmap,
`git branch -a`) e avise a conversa gerente (GER) que a fase começou.

### 3. Entrevistar, antes de escrever qualquer arquivo

Uma rodada só, agrupada em **escopo**, **decisões** e **contexto**. O texto da primeira
pergunta começa pela linha da etapa. As perguntas estão em `references/entrevista.md`. Se a
resposta exigir algo fora de `specs/tech-stack.md`, pare: isso é proposta de mudança de stack e precisa
de aprovação humana antes de virar spec.

**Se há `docs/catalogo.md`, leia-o antes:** a entrevista cita o que já existe. Confira se ele está em dia:

```bash
python3 "${CLAUDE_SKILL_DIR}/../../regua.py" --conferir     # no Windows, python ou py -3
```

Aqui só interessam os `AVISO` de `docs/catalogo.md`: não conte com a linha acusada, nem com outra
fora do formato, e diga, no texto da pergunta do programa, que a skill `catalogo` as corrige. Sem Python,
abra os arquivos que for citar.

### 4. Ler a constituição e os precedentes

`specs/mission.md`, `specs/tech-stack.md` e as specs das fases anteriores, para repetir padrões já
estabelecidos em vez de inventar novos.

### 5. Escrever `specs/AAAA-MM-DD-<<nome>>/`

- **`requirements.md`**: escopo, fora de escopo, decisões com justificativa e alternativa
  descartada, contexto, "padrões a seguir" (o arquivo do repositório que serve de modelo), as notas
  do usuário (com as palavras dele e a data) e o teto de gasto, se houver. Modelo em
  `${CLAUDE_SKILL_DIR}/../../../templates/fase/requirements.md` (os modelos do kit), quando ele
  existir (na cópia sem a `templates/`, siga as seções desta lista)
- **`plan.md`**: grupos numerados de tarefas, cada grupo implementável e revisável sozinho; o
  último grupo é sempre verificação. Com o "parar a cada parte" do bloco "Como o Golem trabalha
  aqui" (`AGENTS.md`), cada grupo tem o tamanho de um arquivo ou de uma função: é o passo que o
  usuário aprova. Cada grupo que escreve código traz a linha **Reaproveita:**, com o que ele usa do que já
  existe (o caminho), "nada parecido" ou, se cria um módulo com um parecido no catálogo, o porquê: sem
  isso, o revisor acusa a repetição. Inclua a tabela vazia "Alterações de escopo durante a fase"
- **`validation.md`**: conforme `references/validacao.md`

**Fato que sustenta decisão vem com fonte.** Cada afirmação sobre o código ou o ambiente leva
`arquivo:linha` e o commit em que foi lida. Decisão do usuário entra com as palavras dele e a data;
o que ela implica tecnicamente fica "a conferir" até alguém verificar o caminho (o host, a
credencial, o comando). Spec escrita de memória é a origem mais comum de retrabalho.

Se a fase gasta dinheiro (API paga, serviço por uso), o teto entra no `requirements.md`, na seção
"Teto de gasto", e o usuário o aprova junto com a spec.

### 6. Fechar

Comece a mensagem pela linha da etapa. Resuma a spec, dê o link de cada arquivo, com o caminho como
texto (`[specs/…/requirements.md](specs/…/requirements.md)`), uma linha do que é cada um e por qual
começar, e **pare**. A implementação é outro passo, com aprovação explícita do usuário. Termine a
mensagem com o fecho do projeto (Resumo, O que você faz agora, Worktree, Espera; formato em
`docs/operacao-das-conversas.md`).

## Restrições

- Nada de dependência fora de `specs/tech-stack.md` sem aprovação humana
- Escopo de uma fase = uma branch mergeável; se não couber, proponha dividir o roadmap
- Critério de validação vago precisa ser reescrito como comando ou passo a passo
- A spec vai à `main` antes do código da fase, quando o `AGENTS.md` assim mandar
