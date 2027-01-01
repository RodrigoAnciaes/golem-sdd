---
name: implementar-fase
description: Executa o plan.md da fase em andamento, grupo por grupo, com a revisão independente que a configuração do projeto pede (revisor e validador, por grupo ou por fase), mantendo a spec e o código em sincronia e parando quando algo exigir decisão humana. Use quando o usuário disser "implementar a fase", "executar o plano", "seguir com o grupo N", "pode implementar" ou invocar /implementar-fase.
license: "MIT. © 2026 Rodrigo Anciães Patelli. Golem SDD, https://github.com/RodrigoAnciaes/golem-sdd (texto em .claude/LICENSE)"
---

# Implementar a fase

**Lê:** `specs/AAAA-MM-DD-<fase>/plan.md` e `requirements.md` primeiro; o código depois, só o que o
grupo em execução toca.
**Escreve:** o código da fase, e a **própria spec** quando a realidade a contradiz. Spec e código
saem sincronizados ou a fase não fechou. No fim, com o ok, as linhas novas do `docs/catalogo.md`.
**Decide:** o detalhe de implementação, sozinha. Para e pergunta quando o plano não cobre um caso
que o usuário final vê, quando aparece dependência nova ou quando a mudança toca uma fronteira com
outro sistema ou outra equipe.

## A etapa

Antes de tudo, releia a seção desta etapa no `WORKFLOW.md` do kit, e só ela:

```bash
awk '/^## 3\./{d=1; print; next} /^## /{d=0} d' "${CLAUDE_SKILL_DIR}/../../../WORKFLOW.md"
```

Confira com ela o que você vai fazer: o que entra, o que sai e o que o usuário decide.

A **linha da etapa** é a que começa por `> Etapa 3 de 6`. Ela vai, copiada sem o `>`, em dois lugares: no
começo do texto da primeira pergunta com botões de cada etapa e na primeira linha de toda mensagem que
termina o turno. Nunca solta entre duas ferramentas: ali o texto não chega ao usuário.

Esta skill passa por três etapas. Rode o mesmo comando, com o número trocado, em cada virada, e use a
linha da etapa em que está:

- **etapa 3:** de novo no começo de cada grupo;
- **etapa 4:** antes de chamar o revisor ou o validador; a linha dela só sai na revisão que vem depois
  da última parte;
- **etapa 5:** ao entrar no grupo de verificação, o último do plano.

Na etapa 3, a linha leva a parte, com o nome dela, e o "Depois" muda:

> Etapa 3 de 6: implementar por grupos, parte 2 de 4 (a tela de busca). Por quê: um pedaço pequeno por
> vez é mais fácil de conferir e de desfazer. Depois: parte 3 (o filtro por data).

- O total não conta o grupo de verificação.
- Com partes pela frente, a mensagem que termina o turno leva sempre a linha da etapa 3, e o "Depois" é a
  parte seguinte, com o nome: também na espera do revisor do grupo e depois do veredito dele.
- Na última parte, o "Depois" é a etapa 4; com a revisão já feita, ou se nenhuma roda, é a etapa 5.

## Antes de escrever código

1. Confirme a branch: precisa ser a da fase, nunca a `main`.
2. Leia, nesta ordem: `requirements.md`, `plan.md`, `validation.md` da fase, e depois
   `specs/tech-stack.md`.
3. Leia o arquivo apontado em "padrões a seguir" no `requirements.md`. Copie o padrão de lá em vez
   de inventar um novo.
4. Busque as lições da área que vai tocar direto em `docs/licoes/`, com o nome do arquivo, do
   comando ou da ferramenta: pela busca do próprio agente (no Claude Code, a ferramenta Grep) ou,
   no shell, `grep -ilE 'termo1|termo2' docs/licoes/*.md`. Nunca `-i` com dois `-e`: o grep do Git
   for Windows aborta (lição `o-grep-do-git-for-windows-aborta-com-i-e-varios-e`). Busque aqui e
   de novo antes de rodar os testes. Vale com ou sem gancho: sem Python, o gancho pode estar
   desligado e o índice envelhece. Armadilha registrada não se paga duas vezes. No Golem central
   (o modo plugin: o kit tem `.claude-plugin/plugin.json` e a raiz do projeto é outra pasta), busque
   também no acervo geral, `${GOLEM_CENTRAL:-$HOME/Golem}/docs/licoes/`, que vale para todo
   projeto. **Com o gancho desligado, ou sem Python,** leia também o `docs/regras-de-area.md`, se
   existir: sem o gancho, ninguém entrega aquelas regras, nem o estilo que o usuário aprovou (as de
   `tipo: gosto`: siga-as no que você escrever).
5. Leia o bloco "Como o Golem trabalha aqui" do `AGENTS.md`: ele diz que revisão roda, quando, e
   se a implementação para a cada grupo. Sem o bloco (um `AGENTS.md` sem as marcas), rode
   `python3 "${CLAUDE_SKILL_DIR}/../../golem.py" aplicar`; sem Python, siga a receita `economico`
   (`${CLAUDE_SKILL_DIR}/../../../docs/guia-configuracao.md`).

## Execução

- **Um grupo do plano por vez**, na ordem. O grupo fecha com:
  1. a suíte da pasta tocada, com a linha de resumo lida (total, falhas, puladas). Erro acumulado
     entre grupos custa muito mais caro para diagnosticar;
  2. a revisão que o bloco pede, por subagentes que não escreveram o código (o revisor lê o diff
     contra a spec; o validador roda os critérios e confere a evidência). Chame cada um com o
     modelo que o bloco diz (o `model` da chamada) e pelo nome que a sessão lista: `golem:revisor`
     e `golem:validador` no plugin, `revisor` e `validador` no kit e na cópia:
     - **por grupo:** o revisor e o validador que estiverem em `sempre`, sobre o diff do grupo;
     - **por fase:** nada aqui. Os que estiverem em `sempre` (ou em `perguntar`, com o sim) rodam
       uma vez, ao fim do último grupo de implementação (antes do grupo de verificação), sobre o
       diff da fase inteira. Com bloqueio, corrija e revise de novo antes de seguir;
     - **`perguntar`:** antes de rodar, a pergunta com botões, com a linha da etapa e o custo no
       texto da própria pergunta (regra 11); só roda com o sim. O caminho rápido também é da regra 11;
  3. **se o usuário pediu commits ao aprovar o plano** (regra 6 do `AGENTS.md`), o commit do
     grupo na branch da fase, por caminho explícito (`git add <arquivos>`, nunca `git add -A`);
     sem esse pedido, o trabalho fica pronto para commit;
  4. as tarefas marcadas `[x]` no `plan.md`;
  5. **com o parar a cada parte:** a linha da etapa, o que o grupo mudou (o `git show --stat
     HEAD` com o commit do grupo, ou o `git diff --stat` sem ele, e o trecho que importa) e uma linha
     do que mudou, e o turno termina esperando o ok do usuário. No último grupo de implementação, a
     revisão por fase, se houver, roda antes dessa parada, e o veredito vai junto.
- **Sem o parar a cada parte, fim de grupo não é fim de turno.** Com o plano aprovado, diga numa
  linha curta, sem fecho, o que mudou, e comece o próximo grupo no mesmo turno. O turno só termina
  num bloqueio real (um PEDIDO à conversa gerente, a GER; uma decisão ou um gasto do usuário; a
  espera da CI; o "Pare e pergunte quando" abaixo) ou com o plano feito. Esperar o revisor do
  grupo em segundo plano também termina o turno, com `Espera: nada — revisor do grupo N`; quando
  o veredito chega, aplique-o, faça o commit do grupo (se o usuário pediu commits) e siga sem
  perguntar. Fechar com `Espera: nada` e grupos pela frente, sem revisor em curso, é o sinal do
  erro.
- **Fim de grupo também não é PR pronto.** Com grupo pela frente, o PR fica em rascunho.
- **Só toque no que a fase pede.** Achou problema fora do escopo? Na primeira que servir: urgente,
  à GER; armadilha que cumpre um dos quatro motivos da regra 7, lição (skill `licao`): com os papéis, na
  hora; sem eles, a oferta de guardá-la vai na mensagem que termina o turno (com o parar a cada parte, a
  do fim da parte); afeta uma frente em andamento, à GER; o resto, uma linha em
  "Depois (não planejado)" do `specs/roadmap.md`, ou no lugar que `docs/operacao-das-conversas.md`
  indicar. Registre, siga a fase e cite o registro na mensagem final.
- **O usuário pediu algo fora do estilo aprovado** (as regras de `tipo: gosto`)? Faça como ele pediu e
  anote na hora, na tabela "Alterações de escopo durante a fase" do `plan.md`, com as palavras dele; no
  formato curto, sem `plan.md`, nas Decisões do `requirements.md`. O revisor não vê a conversa: sem a
  anotação, ele toma o pedido por descuido seu. Avise numa linha, na mensagem que termina o turno (com o
  parar a cada parte, a do fim da parte), com as três saídas: corrigir, deixar assim, me explica.
- **Ao retomar depois de uma compactação de contexto**, releia do disco o `plan.md` e a spec, e
  reconfira na fonte os fatos-chave (heads, citações `arquivo:linha`). Resumo automático carrega a
  conclusão e perde a ressalva.

## Quando a realidade contradiz a spec

Acontece, e é sinal de que a spec está viva. A ordem é sempre a mesma:

1. Pare de implementar.
2. Explique ao usuário o que foi descoberto e as opções, cada uma com a consequência e a
   recomendada primeiro. Com os papéis, a parte de produto vai à EST (abaixo, depois de "Pare e
   pergunte quando").
3. Atualize `requirements.md` (seção Decisões) e `plan.md`.
4. Só então volte ao código.

Registre a mudança na tabela "Alterações de escopo durante a fase" do `plan.md`.

## Pare e pergunte quando

A pergunta, ou a mensagem que termina o turno, começa pela linha da etapa.

- for preciso algo fora de `specs/tech-stack.md`, inclusive dependência transitiva
- a spec for ambígua a ponto de duas implementações razoáveis divergirem no que o usuário final vê
- o caminho mais simples exigir mexer em área marcada como frágil ou sensível
- surgir migração de dados destrutiva, mudança de schema em produção ou alteração de credencial
- a próxima ação gastar dinheiro além do teto aprovado na spec

Com os papéis (o bloco "Como o Golem trabalha aqui" do `AGENTS.md` diz "Conversas: os papéis de
`docs/operacao-das-conversas.md`"), a pergunta de produto (o que o usuário final vê, o escopo) vai
à conversa de estratégia (EST) no cartão de decisão, com o texto original, e não direto ao usuário
(`docs/operacao-das-conversas.md`, "O fluxo das decisões"). Sem EST aberta, ela vai à GER, que
oferece ao usuário abrir a EST num cartão, e o turno espera com `Espera: EST — …`.

## Ao terminar o último grupo

- A mensagem começa pela linha da etapa
- `plan.md` reflete o que realmente foi feito
- As suítes das pastas tocadas passando, com o total e as puladas conferidos
- A revisão por fase, se o bloco a pede, feita sobre o diff da fase inteira
- Diga explicitamente o que **não** foi feito e por quê
- **O catálogo:** a fase criou um módulo ou uma função que outro código pode reaproveitar? Proponha a linha
  dele para o `docs/catalogo.md`, no formato e com a pergunta da skill `catalogo`, e grave só com o ok. Sem o
  arquivo, crie-o como ela diz; se ele não é uma lista de módulos, não mexa nele
- A CI (ou a prova local, se a CI não roda) não precisa rodar a cada grupo: a revisão lê o diff
  antes, e a prova roda uma vez no head final (ordem em `validar-fase`)
- Ofereça a skill `validar-fase` como próximo passo. Não faça merge por conta própria
