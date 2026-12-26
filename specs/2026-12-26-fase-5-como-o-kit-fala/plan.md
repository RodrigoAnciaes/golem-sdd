# Fase 5: como o kit fala com o usuário — Plano

O fluxo é o da receita `completo` do kit (`AGENTS.md`, "Como o Golem trabalha aqui"): revisor e validador
a cada grupo, no Opus; sem parada entre os grupos; o guardião sobre o diff inteiro antes do PEDIDO. O G3,
só de documentação, começou no caminho rápido e saiu dele (ver "Alterações de escopo"). Em cada grupo, as `refs:` das lições que a régua
acusar se acertam no mesmo commit. Um commit por grupo, na branch da fase, aprovado com a
spec em 2026-12-26.

**Antes do G1:** a spec aprovada, e a branch trazida para a `main` do momento, se ela tiver andado, com as
linhas citadas reconferidas.

## G1 — A chave `emojis` (R1)

- [x] `.claude/golem.py`: a chave em `VALORES`; o estado sem resposta, fora do `FORA_DAS_RECEITAS`; as
  duas linhas do `bloco`; o `onde` com "sem resposta (o padrão do Claude Code)".
- [x] `.claude/tests/test_golem.py`, testes novos:
  - sem a linha, o bloco de cada receita não fala de emojis;
  - `"sim"` e `"nao"` põem cada um a sua linha, e outro valor é erro com o número da linha;
  - a do central chega ao `AGENTS.md` de um projeto pelo `aplicar --todos`, e a do projeto vale por cima;
  - na cópia, a do projeto vale, sem erro;
  - o `onde` nos três estados.
- [x] `docs/guia-configuracao.md`: a chave na lista e no exemplo.

## G2 — A etapa (R4)

- [x] `WORKFLOW.md`: a linha pronta nas sete seções, e a frase, na abertura, de que as skills a leem dali.
- [x] As seis skills de etapa: o `awk` da seção no começo, a conferência da seção com o que se vai fazer, e
  os dois lugares em que a linha sai, escritos no passo que faz a pergunta e no que fecha.
- [x] Na `implementar-fase`, também: a parte com o nome e o total, o "Depois" de cada caso, e a releitura da 3
  a cada grupo, da 4 antes da revisão e da 5 no grupo de verificação.
- [x] A `ref` da lição `o-grep-do-git-for-windows-aborta-com-i-e-varios-e`, que cita
  `implementar-fase/SKILL.md:24-28`: sem isso, o `test_as_refs_das_licoes_do_kit_estao_em_dia`
  (`test_regua.py:331`) reprova.
- [x] `.claude/tests/test_plugin.py`, testes novos:
  - as sete seções têm a linha, igual ao texto do R4, e o nome é o do título, em minúscula e sem o
    parêntese;
  - cada skill de etapa lê a seção do número dela (a `implementar-fase`, a 3, a 4 e a 5).

## G3 — Os links, o antes e depois e a marca de suposição (R5, R7)

- [x] `templates/AGENTS.md` e `AGENTS.md`: a convenção "Como falar com o usuário", igual nos dois.
- [x] `spec-de-fase`, `constituicao`, `licao` e `diagnostico`: o passo de fechar. A `diagnostico` ganha
  também a busca da linha `emojis` do central (R2).
- [x] `constituicao/SKILL.md` e `references/legado.md`: `**Suposição:**` no lugar do ⚠️.

## G4 — A `configurar` e a `iniciar-sdd` (R2, R3, R5, R6)

- [x] `configurar/SKILL.md`: a pergunta dos emojis; o antes e depois em palavras simples dentro da
  pergunta de gravar; o fecho com onde gravou e como voltar; a descrição, com o gatilho "quero respostas
  com emojis".
- [x] `iniciar-sdd/SKILL.md`: a busca das duas linhas do central; o nome em texto e o resto numa chamada
  só; a pergunta dos emojis e a gravação; o `aplicar --todos` quando a resposta acabou de ser
  gravada e já havia projetos; o fecho com o que mudou e onde. O passo da cópia manda à `configurar`.
- [x] `README.md` ("Instalar", passo 5, e "Registrar um projeto") e a linha da `configurar` no
  `WORKFLOW.md`.
- [x] As `refs:` da lição `o-aviso-entre-duas-perguntas-fica-no-raciocinio`, que citam linhas da
  `configurar`.

O G4 é só de texto, mas muda o que as skills gravam no central: vai pelo caminho completo.

## G5 — A verificação e o registro

- [x] Os comandos do `validation.md`, com a saída colada, e as rodadas L1 a L4.
- [x] As lições, pela skill `licao`: a nova, da ferramenta de pergunta no `-p` (E2), com a correção da
  `validar-fase/SKILL.md:32-33`; e a evidência do E3 na que já existe.
- [x] **Quem muda, varre:** as contagens e os textos antigos nos documentos e nas skills.
- [x] O guardião sobre o diff inteiro, e as correções dele.

## Alterações de escopo durante a fase

| Data | O que mudou | Por quê | Decidido por |
|---|---|---|---|
| 2026-12-26 | R4: com partes pela frente, a linha é sempre a da etapa 3; na última, com a revisão já feita, o "Depois" é a etapa 5 | na espera do revisor do grupo, a linha da etapa 4 diria "Depois: validar a fase" com grupos por fazer (revisor do G2) | o agente, dentro do R4 |
| 2026-12-26 | O G3 saiu do caminho rápido: revisor e validador | o revisor achou um bloqueio no "como desfazer" da `licao` (regra 11) | o agente, pela regra 11 |
| 2026-12-26 | A `configurar` num projeto com linha própria grava nele, e compara cada linha com a do central antes da receita; na pasta do central, nada muda | a linha do projeto ganha da do central: sem isso, o antes e o depois do R6 prometeria uma mudança que não acontece (guardião e validador do G4) | o agente, dentro do R6 |

## Estado para a retomada

A spec está aprovada e as duas perguntas do cartão, respondidas (2026-12-26). Os grupos de
1 a 5 estão feitos; faltam o PR e o PEDIDO.
