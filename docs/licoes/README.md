# Lições

Armadilhas técnicas e erros de diagnóstico do projeto. Uma lição por arquivo, com frontmatter YAML
para a busca e o gancho, e prosa curta para o resto.

**O que é uma lição:** *"achávamos X, era Y, e descobrir isso custou caro."*

## Onde cada coisa mora

| Lugar | O que guarda | Modo |
|---|---|---|
| `AGENTS.md` | as regras que valem para toda tarefa | imperativo, curto |
| `docs/regras-de-area.md` | as regras que só valem para quem mexe numa área | imperativo, entregue pelo gancho a quem toca a área |
| `docs/adr/` | as decisões caras de reverter | contexto, opções, consequências |
| `specs/` | o que foi construído e por quê | por fase |
| `CHANGELOG.md` | o que mudou, por data | cronológico |
| **`docs/licoes/`** | **a armadilha que custou caro descobrir** | o que se achava × o que é |
| `~/Golem/docs/licoes/` (só no Golem central) | o acervo geral: a lição que vale para qualquer projeto, copiada de um projeto com o seu ok e sem nada dele | o mesmo formato; o gancho a lê em todos os projetos |

Uma lição vira **também** regra quando implica ação obrigatória daqui para frente: no `AGENTS.md`,
se vale para toda tarefa; no `docs/regras-de-area.md`, se só muda a decisão de quem mexe numa área
(a skill `licao`, passo 3, traz o formato). A regra fica lá, curta, e cita a lição; a lição fica
aqui, com o porquê e a evidência. A regra não repete a lição.

## Quando escrever uma

Não é a cada pergunta: um acervo cheio de trivialidades é tão inútil quanto nenhum. Escreva quando
**um** destes quatro motivos acontecer (não confunda com o campo `gatilhos:`, mais abaixo, que diz
em que ação a lição chega):

1. **uma hipótese foi refutada por evidência**: você afirmou algo e a medição mostrou outra coisa;
2. **uma premissa do projeto se revelou falsa**: "o serviço usa o cache", e não usava;
3. **um defeito custou mais de uma rodada** para diagnosticar;
4. **o usuário corrigiu** um entendimento seu.

Se você não consegue escrever a seção "O que se achava", não é lição: é documentação, e o lugar
dela é outro. O limite que o usuário dá ("nunca apague sem me perguntar") vai aos "Combinados" do
`AGENTS.md`, com o sim dele; o gosto de código, à skill `estilo`; outra preferência e o estado do
projeto, à memória do agente.

## Atualizar em vez de criar

Antes de criar, procure (abaixo, "Como buscar"). Se já existe uma lição sobre a mesma armadilha:

- **o mesmo erro voltou noutra forma:** acrescente o caso novo na lição existente, com a data;
- **o sinal mudou ou ficou mais preciso:** reescreva o "Como perceber da próxima vez";
- **a lição estava errada:** corrija e diga, numa linha, o que mudou e quando.

Lição de um sistema que saiu de uso vai para `docs/licoes/arquivo/`: continua consultável, mas sai
do índice e o gancho não a entrega mais. Lição fundida noutra vai para o mesmo lugar, com uma linha
no topo dizendo qual vale.

## Formato

Nome do arquivo: `<id>.md`.

```markdown
---
id: kebab-case-curto-e-descritivo     # igual ao nome do arquivo, sem .md
data: AAAA-MM-DD                      # quando foi descoberta
area: codigo                          # codigo | deploy | contrato | processo
tipo: armadilha                       # premissa-falsa | armadilha | erro-de-diagnostico | custo-escondido
custo: "uma linha: tempo, rodadas, deploy, dinheiro"
gatilho: "o caso, numa linha: o que aconteceu, em palavras simples"
refs:                                 # o caminho, a linha e, entre crases, um trecho dela
  - 'caminho/do/arquivo.py:123 `def a_funcao_citada`'
  - 'specs/AAAA-MM-DD-nome/validation.md'
gatilhos:                             # opcional: em que ação o gancho entrega (ver abaixo)
  - '\bpytest\b'
---

**O que se achava:** duas a quatro linhas.

**O que é:** duas a quatro linhas, com a evidência.

**Como perceber da próxima vez:** o sinal observável. É a seção mais importante.
```

A terceira seção é a que dá valor ao acervo. "Tome cuidado" não serve; serve *"a lista de horários
vem vazia só para os médicos cujo expediente passa da meia-noite"*.

Os dois campos de nome parecido: **`gatilho:`** (singular) é o caso, em prosa: o que aconteceu, e em que
circunstância. O gancho o entrega com a lição, e pede ao agente que o conte ao usuário, em palavras simples;
**`gatilhos:`** (plural, opcional) é a lista de expressões
regulares que dizem ao gancho em que ação entregar a lição (abaixo).

As lições de `docs/licoes/` que vêm com o kit trazem também **`origem: kit`**, logo abaixo do
`tipo:`. Não ponha esse campo nas suas: com ele, o agente conta o caso como "Uma lição do Golem", e não
como algo que aconteceu no seu projeto. E, numa lição do kit, a régua não avisa da ref a um arquivo que
não existe, porque o projeto recebe as lições do kit, e não os testes e as specs que elas citam. (No
repositório do próprio kit é o contrário: toda lição leva o campo, e um teste confere.)

**Depois do "Como perceber", nenhum rótulo em negrito terminado em dois pontos no começo de
linha.** O gancho entrega a seção até o próximo rótulo assim, e o que vem depois não chega. Uma
atualização leva rótulo terminado em ponto: `**Atualização de AAAA-MM-DD: o que mudou.**`.

## Vocabulário controlado

Mantenha `area` e `tipo` nestes valores: é o que faz a busca por campo funcionar. Valor novo só com
motivo, e atualize junto esta lista e o `AREAS_VALIDAS` ou o `TIPOS_VALIDOS` da régua do kit
(`.claude/regua.py`, que recusa valor fora deles). Área nova também pede o `POR_CAMINHO` e o
`POR_COMANDO` do gancho do kit (`.claude/hooks/licoes_relevantes.py`), que dizem em que ação cada
área acende. No Golem central, esses dois arquivos moram no kit, e não no projeto: mudar ali muda
para todos os projetos.

### `area`

- **`codigo`**: o comportamento do código da aplicação e das bibliotecas.
- **`deploy`**: subir, configurar e operar os ambientes (contêineres, nuvem, variáveis, segredos).
- **`contrato`**: a fronteira com outro sistema: API, formato de dados, quem consome o quê.
- **`processo`**: o próprio método: testes, revisão, git, specs, as conversas.

### `tipo`

- **`premissa-falsa`**: acreditávamos em algo sobre o sistema que não era verdade.
- **`armadilha`**: o comportamento é correto, mas engana quem não sabe.
- **`erro-de-diagnostico`**: a leitura da evidência estava errada, não o sistema.
- **`custo-escondido`**: funcionava, mas cobrava um preço que ninguém tinha medido.

## Como o gancho entrega as lições

O gancho do kit (`.claude/hooks/`) roda antes de uma ação do agente (editar ou escrever um arquivo,
rodar um comando) e põe no contexto o caso (o `gatilho:`) e o "Como perceber da próxima vez" das lições
que importam para aquela ação. Uma frase pede ao agente que conte o caso ao usuário, numa linha, se a
lição mudar o que ele faz. Quando o texto todo passa de 10.000 bytes, os casos saem primeiro. Para escolher, o gancho não lê
os arquivos de lição um a um: lê o **índice** que a régua gera
(`.claude/indice/licoes.yaml`) e confere, pelos nomes em `docs/licoes/`, se falta alguma lição nele.
Por isso, **depois de criar ou editar uma lição, rode:**

```bash
git add docs/licoes/<id>.md          # a régua só indexa o que o git conhece
python3 .claude/regua.py --gerar     # no Windows, python ou py -3
```

Esse é o comando na cópia (o kit dentro do projeto). No Golem central, a régua mora no kit: peça à
skill `licao`, que diz o comando com o caminho do kit, ou rode `python3 <pasta do kit>/.claude/regua.py
--gerar` na pasta do projeto.

**No Golem central, dois acervos.** Além das lições do projeto, o gancho lê o acervo geral, em
`~/Golem/docs/licoes/`, com o índice dele em `~/Golem/.claude/indice/licoes.yaml`. Os dois
dividem o teto de lições por ação: a que casou por `gatilhos:` vem antes da que veio só pela área,
e, em cada grupo, as do projeto vêm antes das gerais. Se o mesmo id está nos dois, vale a do projeto. As
gerais chegam num bloco próprio, "Lições do acervo geral". Quem copia uma lição ao acervo geral é
a skill `licao` (o `golem.py subir`), só com o seu ok e nunca de um projeto feito para terceiros (um
estúdio ou outra pessoa); a régua do projeto avisa quando a lição e a cópia geral divergem. Fora do
Golem central (a cópia, o Codex), só o acervo do projeto conta.

A lição que falta no índice ainda chega: o gancho a lê do Markdown e avisa, uma vez por sessão e
por agente, que o índice está defasado, com o id dela. O aviso é para regerar, e não um jeito de
dispensar a régua. Confira: o id novo tem de aparecer no diff do índice. Se não aparecer, o arquivo
não foi visto (faltou o `git add`).

### `gatilhos:` — em que ação a lição chega

Sem `gatilhos:`, o gancho decide pela `area`: toda lição da área da ação é candidata. Para áreas
largas (`processo` acende com qualquer rodada de testes ou `git push`), isso traz lição demais, e
o agente passa a ignorar todas.

Com `gatilhos:`, a lição só é candidata quando um deles casa com a ação, e passa na frente das que
vieram só pela área. A `area` continua obrigatória: é ela que a busca usa.

- Cada item é uma **expressão regular** (Python, sem diferenciar maiúsculas), testada contra o
  **caminho do arquivo** da ação e contra o **comando** inteiro. Basta um casar.
- O caminho pode chegar absoluto. Não ancore com `^`: escreva `/specs/` ou
  `specs/[^/]+/plan\.md$`, nunca `^specs/`.
- **Lista em bloco, um item por linha, entre aspas simples** (`  - '\bpytest\b'`): dentro delas,
  nada é escape. Entre aspas duplas, o YAML come a barra (`"\b"` vira outro caractere).
- **Não ponha gatilho que case com tudo.** `.`, `.*`, `git`, `py` ou `docs/` casam com quase toda
  ação e trazem de volta o ruído. **O gatilho casa com a ação, não com a ferramenta:** com a ação
  em que o erro acontece, e não com a ferramenta que o revelou. `\bgit\s+push\b`, não `git`. Antes
  de gravar, pense em três ações comuns que **não** deveriam receber a lição e confira que nenhuma
  casa.
- Regex inválida não derruba o gancho: ele a ignora. Quem acusa é a régua, no `--gerar`.

## Como buscar

Exclua este `README.md` da busca: ele contém o modelo e aparece em toda busca por campo.

```bash
# por área
grep -l '^area: deploy' docs/licoes/*.md | grep -v README.md

# por tipo
grep -l '^tipo: premissa-falsa' docs/licoes/*.md | grep -v README.md

# por assunto, no texto todo
grep -il 'cache' docs/licoes/*.md | grep -v README.md

# o que toca um arquivo específico
grep -l 'src/agenda/' docs/licoes/*.md | grep -v README.md
```

Exemplos de lições prontas estão nesta pasta.
