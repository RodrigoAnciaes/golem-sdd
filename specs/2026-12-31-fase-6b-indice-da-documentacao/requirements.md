# Fase 6b: o índice da documentação do projeto — Spec curta

Formato curto (regra 1 do `AGENTS.md`): sem borda externa, sem deploy, cabe num dia. Branch
`fase-6b-indice-da-documentacao`, cortada de `9fd8ae1` (a `main` em 2026-12-31, com o PR 25). Os fatos do
kit foram lidos nesse commit.

**Estado:** aprovada pelo autor do kit em 2026-12-31, com a opção A: "Aprovo a A", em resposta a "Aprova a spec da
fase 6b, com um commit por passo na branch?".

## Objetivo

A conversa nova vê o título de todos os documentos do projeto antes de escolher o que abrir, e abre só os do
assunto.

**O pedido** (decisão 15, 2026-12-11): "Se nós escrevêssemos documentação de algum projeto que usa esse nosso
fluxo de SDD, já estaria definido para triar o índice dessa documentação? Para você não ter que ler a
documentação toda".

## Escopo

**R1. O índice sai na hora, na `iniciar-conversa`.** O passo 2 passa a se chamar "A fase de hoje e o que já está
escrito", e o bloco de comandos dele ganha duas linhas. Nenhum arquivo novo, nada a gerar, nada a manter, e o
usuário não muda a documentação que já tem.

```bash
grep -rm1 '^# ' --include='*.md' --exclude-dir=licoes docs      # o índice: o título de cada documento
grep -rL '^# ' --include='*.md' --exclude-dir=licoes docs       # os sem título: julgue pelo nome
```

**R2. A regra de uso, logo depois do bloco,** com este texto (a segunda frase mudou na validação; ver "Mudança durante a
fase"):

> **Leia o índice inteiro, sem filtrar por palavra,** antes de escolher o que abrir na `docs/`: a busca por palavra
> não acha o documento que diz a mesma coisa com outras palavras. **Abra um por vez, a começar pelo título mais
> próximo do assunto,** e outro só se o que você leu mandar a ele ou não responder: título parecido não é motivo para
> abrir. Num documento longo, veja antes as seções (`grep -n '^##* ' <arquivo>`) e leia só a que interessa.

**R3. A tabela do passo 3.** A linha de decidir stack hoje manda abrir a `docs/adr/` inteira
(`.claude/skills/iniciar-conversa/SKILL.md:65`). Ela muda, e entra outra:

> | **decidir stack ou dependência** | `specs/tech-stack.md` e, pelo índice, os ADRs do assunto | os outros ADRs |
> | **seguir uma regra ou um guia do projeto** | pelo índice, os documentos do assunto | o resto da `docs/` |

O "**Lê:**" do começo da skill passa a citar os títulos da `docs/`.

**R4. O registro, no `docs/plano-produto.md`:** a linha "a documentação do projeto e os ADRs" na tabela da decisão 13,
com "os títulos, lidos na hora"; a decisão 24, com as palavras do autor do kit sobre esta spec; e "em `9fd8ae1`" na
citação `SKILL.md:65` da decisão 15, que passa a apontar outra linha. A linha da 6b na seção 7 diz
"gerado e conferido pela régua": o acerto se pede à GER, que é a dona da seção.

## Fora de escopo

- **O pedido direto que contraria um ADR, sem a `iniciar-conversa`.** No projeto difícil da medição, o Haiku não viu o
  ADR em nenhuma de 5 sessões; em 3 delas, o `AGENTS.md` trazia uma linha sobre isso. O Sonnet viu nas 2 dele. Como a
  linha não resolveu, o `AGENTS.md` não muda. Fica para levar à EST.
- **As outras skills.** O roteiro só nomeia a `iniciar-conversa`, e nenhuma falha foi vista nas outras.
- **As lições**, que têm índice e gancho próprios. O `docs/regras-de-area.md` e o `docs/catalogo.md` aparecem como uma
  linha cada; a busca deles não muda.
- **O que não é Markdown**, e a documentação fora da pasta `docs/`.
- **A peça comum** entre as lições, o catálogo e este índice: um é gerado, outro é aprovado, e este é uma busca. Não há
  código a compartilhar.

## Decisões

**Aprovada a A, que muda o que o roteiro diz.** O roteiro pede um índice "gerado e conferido pela
régua, com o mecanismo do catálogo". São dois modelos: a régua gera o índice das lições (`gerar_licoes`, em
`.claude/regua.py`); o catálogo é proposto pela skill, aprovado pelo usuário e só conferido (`problemas_do_catalogo`). A
proposta não segue nenhum dos dois. Com isso, cai o motivo técnico da decisão 15, o de reusar o mecanismo do catálogo.

- **A (aprovada): o índice calculado na hora,** na skill. Está sempre em dia, porque não existe cópia. Não precisa de
  Python, e serve igual ao kit copiado e ao Golem central, porque nenhum comando cita um arquivo do kit. Segue a
  decisão 13, que põe a busca na hora no documento vivo: a documentação de um projeto se edita à mão, a qualquer
  hora. Custa umas dez linhas de skill e um teste, e se desfaz sem migração.
- **B: um arquivo gerado pela régua**, como o roteiro diz. Traria os mesmos títulos, mas cada documento novo ou de título
  mudado o deixaria velho até o próximo `--gerar`, a régua reprovaria nesse meio-tempo, e sem Python ele não existiria.
- **C: não mudar nada.** É defensável: num projeto comum, o agente já acha o documento pela busca por palavra (8 de 8).
  Num projeto grande e de nomes mudos, montado para o caso, o Haiku deixou de achar em 1 de 5. É um indício, e não
  uma taxa.

**Do agente, aprovadas com a spec:**
- **Só o título, sem a primeira frase.** Descartada: com ela, o índice de 210 documentos vai de 10 mil a 48 mil bytes, mais
  do que uma saída de comando mostra inteira. Nas quatro sessões da forma final, o título bastou.
- **No bloco de comandos, e não numa seção à parte.** À parte, o índice rodou em 2 de 6 sessões com a skill e foi lido
  inteiro em 1. No bloco, mas sem o "leia inteiro, sem filtrar", em 1 de 3. No bloco e com a frase, em 4 de 4.
- **Sem um comando para o status dos ADRs.** A forma medida tinha um, e nenhuma sessão o rodou. Não faz falta: o ADR
  substituído diz no topo qual o substituiu, no modelo do kit (`templates/adr.md`).
- **A `docs/` inteira, e não só o que o git rastreia:** o documento recém-escrito também conta.

**Mudança durante a fase** (2026-12-31, da conversa, na validação): o texto aprovado do R2 dizia "Abra só os que o título
apontar." Com ele, o Opus abria a vizinhança do assunto: 18 e 15 documentos, em duas sessões com a leitura liberada, e o
limite da L1 é 8. Na primeira sessão ele abriu 6 só porque a permissão do teste recusou o comando que pedia 15; quem
achou isso foi o guardião. Com o kit de `9fd8ae1`, ele abriu 16 numa sessão; a
outra, com 2, teve uma busca recusada e não serve de medida. O texto novo diz por onde
começar e quando parar, e o Opus abriu 2 ou 3 em três sessões, com a resposta certa. Os critérios não mudaram.

## Contexto

**A base:** 315 testes, 0 falhas, 0 pulados, e a régua `ok`, rodados em 2026-12-31.

**A medição** (2026-12-31): 38 sessões do `claude -p`, em configuração isolada e em projetos inventados. As tarefas:
- **a regra:** achar a regra do crédito por atraso, com a `iniciar-conversa`. No projeto difícil, o pedido usa palavras
  diferentes das do documento; no comum, foi feito dos dois jeitos;
- **o ADR perguntado:** "o que já foi decidido sobre isto?", sem skill;
- **o ADR contrariado:** um pedido direto de código que um ADR desaconselha, sem skill.

Quantas respostas saíram certas:

| Projeto e tarefa | Kit de hoje | Índice em prosa | No bloco, 1ª forma | No bloco, forma final |
|---|---|---|---|---|
| **comum** (60 documentos, 410 mil bytes, nomes claros): todas, Haiku e Sonnet | 8 de 8 | 8 de 8 | — | — |
| **difícil** (210 documentos, 2 milhões de bytes, nomes como `r-039.md`): a regra, Haiku | 4 de 5 | 0 de 1 | 3 de 3 | 4 de 4 |
| difícil: a regra, Sonnet | 1 de 1 | 1 de 1 | — | — |
| difícil: o ADR contrariado, Haiku | 0 de 2 | 0 de 1 | 0 de 2 | — |
| difícil: o ADR contrariado, Sonnet | 1 de 1 | 1 de 1 | — | — |

As duas formas do meio traziam também uma linha no `AGENTS.md`, que a forma final não tem. A forma final é a do R1 ao
R3, com a segunda frase do R2 como foi aprovada, mais o comando do status dos ADRs, que nenhuma sessão rodou e que saiu.

- **Ler a documentação toda não aconteceu:** o que entrou da `docs/` numa sessão ficou perto de 60 mil bytes, no máximo, nos
  dois projetos.
- **A falha vista é outra:** o agente não acha o documento e diz que ele não existe ("ela não está escrita no
  repositório"). Foi no Haiku, em duas sessões: uma com o kit de hoje e uma com o índice em prosa, que ele não rodou.
- **O custo do índice:** 9.821 bytes no projeto de 210 documentos e 3.378 no de 60, de 47 a 56 por documento, só quando a skill roda.

**Os limites, exercitados no Git Bash em 2026-12-31:**
- nome com espaço, acento e fim de linha do Windows: sai certo;
- arquivo com BOM: aparece só pelo nome, na linha dos sem título;
- um comentário `# …` num bloco de código que vem antes do título, ou num documento sem título: aparece como título;
- arquivo que não é UTF-8: o título sai com os acentos quebrados ou, conforme a máquina, não sai;
- sem a pasta `docs/`, o `grep` diz que ela não existe, e a skill segue;
- saída longa: nesta sessão, uma de 30,7 KB foi para um arquivo, com só 2 KB à vista. O índice chegaria a isso com uns
  500 documentos. Se a chamada sai com erro, o corte vem antes, em uns 10 mil caracteres, perto de 200 documentos: foi
  o que cortou o índice numa sessão da medição.

Não testados: o `grep` do macOS e o Codex.

## Como fazer

1. A `iniciar-conversa` (R1 a R3) e um teste em `.claude/tests/test_plugin.py`, que tira os dois comandos da skill e os
   roda num projeto de teste. Revisor e validador.
2. O `docs/plano-produto.md` (R4). Só o revisor, pelo caminho rápido.
3. O `validation.md` inteiro e o guardião sobre o diff do PR.

**Reaproveita:** o bloco do passo 2 da `iniciar-conversa`; e, para o teste, o que lê o `awk` das etapas de dentro das skills
(`.claude/tests/test_plugin.py:145`).

Um commit para a spec e um por passo, na branch da fase.

## Gasto

Nenhum dinheiro. No limite de uso do autor do kit, a medição desta spec usou 38 sessões, e a validação prevê 9. Se uma
falhar, o conjunto daquele modelo se refaz depois da correção, e o total sai no `validation.md`: foram 26.
