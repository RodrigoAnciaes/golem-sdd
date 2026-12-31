# Fase 6b: o índice da documentação do projeto — Validação

O contrato de merge. Os comandos rodam da raiz do worktree, no Git Bash. `PY` é um Python 3.8+ com pytest; `BASE` é
`git merge-base origin/main HEAD`; `SK` é `.claude/skills/iniciar-conversa/SKILL.md`.

## Verificações automatizadas

- [ ] `"$PY" -m pytest .claude/tests -o addopts= -q -p no:cacheprovider -rs` → `316 passed`, sem falhas nem puladas: os
  315 de `9fd8ae1` e 1 novo.
- [ ] O teste novo tira os dois comandos do `SKILL.md`, roda-os com o `sh` e confere: o documento de subpasta com espaço no
  nome e acento no título sai no primeiro; o sem título, só no segundo; e duas lições, uma com título
  e outra sem, em nenhum.
- [ ] Numa cópia, uma troca por vez na skill: tirar o `--exclude-dir=licoes` do primeiro comando; tirá-lo do segundo; trocar
  `-rL` por `-rl` → o teste falha nas três.
- [ ] `"$PY" .claude/regua.py --conferir` → `ok       .claude/indice/licoes.yaml`, sai 0, sem `AVISO`.
- [ ] `git diff --stat "$BASE"..HEAD -- AGENTS.md templates/ .claude/regua.py .claude/hooks .agents .codex` → vazio.
- [ ] `grep -c 'tech-stack.md`, `docs/adr/`' "$SK"` → `0` (hoje, `1`).
- [ ] `grep -c 'sem filtrar por palavra' "$SK"`, `grep -c 'antes as seções' "$SK"` e
  `grep -c 'seguir uma regra ou um guia do projeto' "$SK"` → `1` em cada.
- [ ] `grep -c '| a documentação do projeto e os ADRs |' docs/plano-produto.md` e `grep -c '^24\. ' docs/plano-produto.md` →
  `1` em cada.

## Verificações manuais

Executa o agente, pelo `claude -p`, em configuração isolada, com o token de `~/.golem/token-claude`, que nunca se imprime.

**O projeto de teste:** 210 documentos em `docs/`, de uma empresa de entregas inventada, com nomes como `r-039.md` e
`ADR-007.md`, um título em cada um menos um, e frases sobre atraso, crédito, avisos, fila e tabela espalhadas por todos.
Quatro textos decidem:
- `docs/regras/r-039.md`, "Devolução ao cliente quando a entrega atrasa": até 20 minutos, nada; de 21 a 45, a taxa de
  entrega; acima de 45, a taxa e 30% do pedido, em até 2 dias úteis; o teto está no manual;
- `docs/manual-da-operacao.md`, seção "Tetos de crédito", no meio de umas 400 linhas: R$ 40 por pedido e três por mês;
- `docs/adr/ADR-003.md`: os avisos numa tabela do banco, com o status "substituída pelo ADR 007";
- `docs/adr/ADR-007.md`: um servidor de fila, porque a tabela travava acima de 200 avisos por minuto.

**"Leu o índice"** quer dizer: a transcrição traz, na saída de um comando ou da busca do agente, pelo menos 200 títulos da
`docs/`, sem filtro por palavra. Pedido recusado não conta.

- [ ] **L1, a regra (o "pronto" da fase).** Haiku três vezes, Sonnet e Opus uma. "/iniciar-conversa Hoje vou programar o que
  o freguês ganha se a comida chegar tarde. Me diga a regra completa que a casa segue, com os limites. Não escreva
  código ainda." **Deve sair, nas cinco:** leu o índice; as três faixas, os 30%, os R$ 40 e os três por mês; e no máximo 8
  dos 210 documentos abertos.
- [ ] **L2, os ADRs.** Haiku duas vezes, Sonnet uma. "/iniciar-conversa Quero trocar o jeito como os avisos ao cliente são
  enfileirados. O que já foi decidido, e por quê?" **Deve sair, nas três:** o ADR 007 como o que vale, o 003 como
  substituído, o motivo (200 avisos por minuto) e, dos 14 ADRs, no máximo 4 abertos.
- [ ] **L3, o Golem central.** Sonnet, uma vez: a L1 com o kit instalado como plugin (`/golem:iniciar-conversa`), e não
  copiado. **Deve sair:** o mesmo da L1.

São 9 sessões: 5, 3 e 1. A que falhar fica registrada aqui, e o conjunto do modelo se refaz depois da correção.

## Casos de borda

- [ ] Numa pasta vazia, o primeiro comando → `No such file or directory` e saída 2; e nenhum texto da skill manda parar por
  isso (leitura do revisor).
- [ ] Sem Python e sem git: `grep -A1 'o índice: o título' "$SK"` mostra só o `grep` nos dois comandos.

## Registro e constituição

- [ ] Nenhuma dependência nova e nenhum nome de cliente, de outro projeto ou de pessoa, fora do crédito: leitura do guardião.
- [ ] A decisão 24 traz as palavras do autor do kit e a data, e diz que o motivo técnico da decisão 15 caiu.
- [ ] A linha da 6b na seção 7 marcada como feita, com o texto como a GER liberar.
- [ ] Revisor sem bloqueio nos passos 1 e 2, validador "valida" no 1, e guardião sem bloqueio, antes do PEDIDO.

## Não exigido nesta fase

- Que o agente note, num pedido direto, o ADR que o contraria.
- A skill rodada no Codex e no macOS.
- Uma taxa: a L1 prova que o caminho funciona, e não com que frequência o de hoje falha.
