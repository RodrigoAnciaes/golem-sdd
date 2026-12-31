# Fase 6: estilo e reaproveitamento — Plano

O fluxo é o da receita `completo` do kit (`AGENTS.md`, "Como o Golem trabalha aqui"): revisor e validador a
cada grupo, no Opus; sem parada entre os grupos; o guardião sobre o diff inteiro antes do PEDIDO. Em cada
grupo, as `refs:` das lições que a régua acusar se acertam no mesmo commit. Um commit por grupo, na branch da
fase, aprovado com a spec.

**Antes do G1:** a spec aprovada e a branch trazida para a `main` do momento, com as linhas citadas
reconferidas.

## G1 — O gancho e a régua das regras (R2, R3, R5)

- [x] `.claude/hooks/licoes_relevantes.py`: a lista de extensões, ao lado do `POR_CAMINHO`; a frase do gosto,
  antes das regras, quando alguma nova é de gosto; o topo do arquivo, com a linha `tipo:`.
- [x] `.claude/regua.py`: o número repetido e o `tipo:` de outro valor como erro; o número e o tamanho das de gosto
  como aviso; o topo do arquivo.
- [x] `test_gancho.py`, testes novos:
  - o arquivo de código fora de `src/` recebe a regra, no `file_path` e no `apply_patch`, com a extensão em
    maiúscula também; `notas.md` e `dados.csv` não recebem;
  - a frase do gosto sai uma vez com duas regras de gosto, e não sai só com regras sem `tipo:`;
  - as sete do Roblox, 7 regras de gosto de 350 bytes e as duas maiores lições do kit, uma em cada acervo do
    modo plugin, saem sem o aviso de corte.
- [x] `test_regua.py`, testes novos: o número repetido e o `tipo:` inválido reprovam, e uma linha
  `tipo:` no corpo da regra não; a oitava regra de gosto e a de 351 bytes e o `tipo: gosto` fora do
  lugar avisam e saem com 0; no limite, nada.
- [x] `README.md` ("O que adaptar primeiro", a parte do `POR_CAMINHO`) e a skill `licao`, passo 3 (a linha
  `tipo:`, opcional).

## G2 — O catálogo (R4, R5)

- [x] **Antes da skill, a leitura pelo Studio:** com o Studio aberto pelo autor do kit num jogo de teste, listar os
  scripts e ler um pelo Studio MCP. Se não der, a pergunta volta a ele pela conversa de estratégia. Feita em
  2026-12-29, depois da skill, porque antes o Studio estava fechado: funciona.
- [x] `.claude/regua.py`: a leitura do `docs/catalogo.md` e os três avisos.
- [x] `.claude/skills/catalogo/SKILL.md`: a skill, com a parte do Studio marcada como "o extra Roblox".
- [x] `test_regua.py`, testes novos: a linha em dia não avisa; avisam a fora do formato, o arquivo ausente e
  o trecho que sumiu, com a saída 0; o `~/` se resolve; o caminho do Studio se pula, e o
  `game.py` da raiz, não; sem o arquivo, nada.
- [x] `test_credito.py`: a `catalogo` na lista `SKILLS`.

## G3 — O estilo (R1, R2)

- [x] `.claude/skills/estilo/SKILL.md`: a skill, com a pergunta por regra, o gosto separado do risco, o
  exemplo sem o nome de outro projeto, as linguagens, o limite de 7, o mudar e o tirar, e o fecho.
- [x] `test_credito.py`: a `estilo` na lista `SKILLS`.

O G3 é só de texto, mas muda o que se grava no projeto do usuário: vai pelo caminho completo.

## G4 — A conferência e o caminho até as skills (R6, R7)

- [x] `.claude/agents/revisor.md`: abrir as regras e o catálogo, procurar o parecido de cada módulo ou função
  nova, e a tabela da gravidade.
- [x] `spec-de-fase/references/entrevista.md` e o passo 5 do `SKILL.md`; `templates/fase/plan.md` e
  `curta.md`: a linha **Reaproveita:**.
- [x] `implementar-fase/SKILL.md`: as regras sem o gancho, o pedido fora do estilo anotado no `plan.md`
  (no formato curto, nas Decisões do `requirements.md`) e a proposta das linhas do catálogo no fim da fase.
- [x] `templates/AGENTS.md` e `AGENTS.md`: o catálogo na regra 10, igual nos dois.
- [x] `README.md`, `WORKFLOW.md`, `docs/guia-roblox.md` e a linha da `iniciar-sdd`.
- [x] `docs/plano-produto.md`, seção 4: os itens 3, 4 e 5 do estilo e o catálogo, conforme esta spec; e, na seção
  8, a decisão 22, com as duas respostas do autor do kit de 2026-12-29.

## G5 — A verificação e o registro

- [x] Os 3 programas do autor do kit, perguntados a ele: não há, e a M2 mudou (ver a tabela abaixo).
- [x] Os comandos do `validation.md`, com a saída colada, e as rodadas L1 a L6, M1 a M3.
- [x] **Quem muda, varre:** as contagens e os textos antigos nos documentos, nas skills e nos agentes.
- [x] As lições que a fase ensinar, pela skill `licao`: `o-numero-da-regra-que-saiu-nao-serve-a-outra` e
  `a-linha-certa-do-exemplo-nao-prova-a-regra`.
- [x] O guardião sobre o diff inteiro, e as correções dele: até `87856ec` e, de novo, até `bbe4bb6`.

## Alterações de escopo durante a fase

| Data | O que mudou | Por quê | Decidido por |
|---|---|---|---|
| 2026-12-29 | o número da regra nova é o maior do arquivo mais um, e não o próximo livre | a validação do G3 mostrou que o gancho não entrega a regra posta no número de uma que saiu | o agente (detalhe de implementação) |
| 2026-12-29 | a skill `estilo` também põe de volta uma regra que saiu | sem isso, o "como desfazer" do R1 não tinha caminho | o agente (detalhe de implementação) |
| 2026-12-30 | a M2 roda em três programas de código aberto, e o "é o meu jeito?" fica para a primeira pessoa com código próprio | o autor do kit não tem três programas seus | o autor do kit: "Dividir a prova em duas (Recomendado)" |
| 2026-12-30 | a `estilo` confere cada afirmação da regra, com casos listados, só nos arquivos apontados, e mostra a contagem na pergunta | a M2 achou uma regra que o código contradizia e outra contada por alto | o agente (detalhe de implementação) |
| 2026-12-31 | a arrumação da docstring conta como estilo | a definição de formatação pura deixava dúvida | o autor do kit: "A" |
| 2026-12-31 | o exemplo é uma linha só e segue o texto que o usuário corrige ou muda; entrou a L6 | o guardião achou que a regra podia ser gravada com um exemplo que a desmente | o agente (detalhe de implementação) |

## Estado para a retomada

A spec foi aprovada em 2026-12-29. A branch parte de `b7b33f2`. O G1 ao G5 estão feitos. Falta o
merge, pelo PEDIDO à GER.
