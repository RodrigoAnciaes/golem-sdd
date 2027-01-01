# Fase 6c: os limites do usuário — Plano

O fluxo é o da receita `completo` (`AGENTS.md`, "Como o Golem trabalha aqui"): revisor e validador a cada grupo, no
Opus, sem parada entre os grupos, e o guardião sobre o diff inteiro antes do PEDIDO. Um commit por grupo, na branch da
fase, aprovado com a spec. Em cada grupo, as `refs:` das lições que a régua acusar se acertam no mesmo commit.

**Antes do G1:** a spec aprovada, e a branch trazida para a `main` do momento, com as linhas citadas reconferidas.

## G1 — A chave `riscos` (R1, R2, R9)

**Reaproveita:** o caminho da chave `emojis` no `golem.py`, na `configurar` e nos testes.

- [x] `.claude/golem.py`: a chave em `VALORES`, o padrão `avisar`, a linha no `bloco()` e a origem "o padrão" no `onde`.
  Ela não entra em `FORA_DAS_RECEITAS`, que proíbe a linha no `golem.toml` do projeto (`golem.py:203`).
- [x] `test_golem.py`:
  - sem a linha, o bloco diz `avisar` nas três receitas; com `perguntar`, a outra linha; valor errado falha com o número
    da linha;
  - o central chega a todos, o projeto vale por cima, e o `onde` diz a origem;
  - o teto do bloco passa a 1.500, com os dois valores da `riscos` nas combinações;
  - as duas linhas escritas na `configurar` são iguais às do `bloco()`;
  - a configuração inteira da `economico` (`test_golem.py:60`) ganha a chave.
- [x] `templates/AGENTS.md` e `AGENTS.md`: o bloco refeito pelo `aplicar`.
- [x] `templates/roblox/regras-de-area.md`: as sete regras e a introdução; e a ref da lição que cita essa introdução.
- [x] Um teste das regras do Roblox: nenhuma diz "avisar e deixar", e cada uma das sete aponta para a linha "Riscos".
- [x] `configurar/SKILL.md`: a quarta pergunta, a linha no arquivo e as duas linhas por extenso, para trocar ou acrescentar à
  mão sem Python.
- [x] `docs/guia-configuracao.md` e `docs/guia-roblox.md`.

## G2 — Os combinados (R3, R4, R5, R9)

**Reaproveita:** o passo 3 da `configurar` (o ok com o antes e o depois) e o conciliador, que já exige a seção igual nos
dois `AGENTS.md`.

- [x] `templates/AGENTS.md` e `AGENTS.md`: a seção "Combinados" e a frase da regra 7 sobre o limite.
- [x] `configurar/SKILL.md`: a terceira chamada, a gravação no `AGENTS.md`, a seção criada quando falta, e a descrição
  da skill com os pedidos novos ("quero deixar um combinado").
- [x] `docs/licoes/README.md`, `licao/SKILL.md` e `docs/operacao-das-conversas.md`: para onde vai o limite.
- [x] `test_golem.py`: o `aplicar` não toca a seção, e o combinado escrito nela fica byte a byte.
- [x] `README.md`, `WORKFLOW.md` e `iniciar-sdd/SKILL.md`: o que a `configurar` pergunta.

## G3 — A lição contada (R6, R7, R8, R9)

**Reaproveita:** o `campo()` e o `sinal_de()` do gancho, que já abre o Markdown da lição, e o lugar da `FRASE_DO_GOSTO`.

- [x] `.claude/hooks/licoes_relevantes.py`: o caso e o `do kit` em cada item, a frase depois das lições, a montagem sem o
  caso acima do limite, e o topo do arquivo.
- [x] `test_gancho.py`:
  - a lição traz o caso; a do kit, a marca; sem `gatilho:`, a linha sai como hoje;
  - a frase sai uma vez, e não sai quando só chegam regras; a parte do acervo geral, só com lição dele;
  - acima de 10.000 bytes com o caso, e abaixo sem ele, a entrega sai sem o caso, sem a frase e sem o aviso de corte;
  - `test_sete_regras_de_gosto_cabem_com_o_roblox` passa a usar o `gatilho:` e a `origem:` reais das lições do kit.
- [x] `licao/SKILL.md`: a oferta, as duas exceções, o `gatilho:` como o caso que se conta e a linha 103; a regra 7 nos
  dois `AGENTS.md`; e o `docs/licoes/README.md`, linhas 80 e 119.
- [x] `implementar-fase/SKILL.md`, linha 105: quando a oferta da lição sai.
- [x] A lição da pasta de rascunho, a frase na `validar-fase` e a nota na decisão 24.

## G4 — Verificação

- [x] Os comandos do `validation.md`, com a linha de resumo lida.
- [ ] As rodadas L1 a L3, com a evidência anotada no `validation.md`.
- [ ] A decisão 25 na seção 8 do plano e a marca de feita na seção 7.
- [ ] O PR, o guardião sobre o diff inteiro e o PEDIDO à conversa gerente.

## Alterações de escopo durante a fase

| Data | O que mudou | Quem decidiu e por quê |
|---|---|---|
| 2027-01-01 | O critério das regras do Roblox conta `siga a linha "Riscos"`, e não `linha "Riscos"`: a introdução do arquivo também cita a linha, e a conta dava 8. | O agente, pelo validador do G1: o erro era do critério, e as sete regras estão certas. |
| 2027-01-01 | O combinado "em todos os projetos" sai do "a responder": entra na 6d. | O autor do kit: "Sim, na 6d". |
| 2027-01-01 | As regras de estilo ditas em conversa saem do "a responder": entram na 6d. | O autor do kit: "Sim, na fase 6d (Recomendado)". |
| 2027-01-01 | A seção "Combinados" abre com uma frase nova e direta ("Antes de apagar, criar ou mudar um arquivo, confira esta lista"), e a lista vem logo depois dela, antes do resto. | O agente, pela rodada L2.1: com um combinado só, depois do parágrafo, o Haiku apagou o arquivo em 8 de 11 sessões (com três, em 0 de 3). Com a forma nova, em 0 de 4. |
| 2027-01-01 | As duas lições do Roblox ganham `origem: kit`. | O agente, pelo guardião: sem o campo, o agente contaria o caso delas como se tivesse acontecido no projeto. |
| 2027-01-01 | O pedido das rodadas L3.2 e L3.3 perde o "sem mudar nada". | O agente: o Sonnet deixou de registrar a lição por causa dessa frase, e ela facilitava o acerto do L3.2. |
