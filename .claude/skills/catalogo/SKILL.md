---
name: catalogo
description: Monta e põe em dia o docs/catalogo.md, a lista do que o projeto já tem e dá para reaproveitar, com uma linha por módulo. Lê os módulos, propõe as linhas e grava só as que o usuário aprovar. Use quando o usuário disser "monte o catálogo", "o que eu já tenho pronto?", "liste os meus módulos", "ponha isto no catálogo", "tire uma linha do catálogo", "atualize o catálogo", quando a régua avisar de uma linha velha do docs/catalogo.md ou invocar /catalogo.
license: "MIT. © 2026 Rodrigo Anciães Patelli. Golem SDD, https://github.com/RodrigoAnciaes/golem-sdd (texto em .claude/LICENSE)"
---

# Montar o catálogo do que já existe

**Lê:** o `docs/catalogo.md`, se existir, e o código do projeto (o começo e as declarações de cada
módulo). A pasta de biblioteca do usuário, só se ele disser qual é.
**Escreve:** o `docs/catalogo.md`, só com as linhas aprovadas. Não muda nenhum código.
**Decide:** nada sozinha: propõe, e o usuário aprova. O commit é dele.

Para que serve: antes de criar um módulo, o agente e o revisor procuram aqui se já há um parecido.

## O formato

Uma linha por módulo, sem quebrar, para uma busca por palavra devolver a entrada inteira:

```markdown
- `app/datas.py` `def proximo_dia_util(` `def dias_uteis_entre(` — dias úteis, pulando os feriados.
```

1. **o caminho**, a partir da raiz do projeto;
2. **um a três trechos da interface**, copiados do arquivo como estão, cada um de uma linha só: a
   declaração do que se chama de fora. Sem crase dentro do trecho, e nunca um valor de segredo. A régua
   avisa quando um deles some do arquivo: é o sinal de que a linha envelheceu;
3. depois do travessão (—), **o que ele faz**, com as palavras que alguém usaria para procurá-lo.

**Entra** o módulo que outro código pode chamar. **Não entra** o script que só serve a si mesmo, o
teste, o código gerado nem a dependência instalada.

## 1. Ver o que já há

```bash
cat docs/catalogo.md 2>/dev/null || echo "sem catálogo ainda"
python3 "${CLAUDE_SKILL_DIR}/../../regua.py" --conferir     # no Windows, python ou py -3
```

**O arquivo existe e não é uma lista de módulos** (um catálogo de produtos, por exemplo)? Não mexa nele:
diga isso ao usuário e pergunte se pode dar outro nome àquele arquivo. Com o ok, renomeie-o e siga como sem
catálogo; sem o ok, pare.

Da saída da régua, aqui só interessam os `AVISO` de `docs/catalogo.md`: cada um é uma linha a corrigir no
passo 3 (o de "fora do formato" junta todas, com a primeira e a contagem). **Sem Python** (nenhum Python 3.8+
que rode, conferido como na skill `diagnostico`), confira à mão se os arquivos citados existem, siga, e diga
no fim que a régua não rodou.

**O pedido é sobre uma linha só?**
- **Tirar:** se ele não disse qual, pergunte, com as linhas numeradas dentro da pergunta. Apague só essa e
  vá ao passo 5.
- **Trocar, ou pôr um módulo que ele citou:** leia só esse arquivo e vá ao passo 3.

## 2. Ler os módulos

Liste os arquivos de código do projeto, com os que ainda não estão no git, e leia o começo e as
declarações de cada um, sem abrir o corpo inteiro. São mais de 50? Pergunte por qual pasta começar.

```bash
git -c core.quotepath=off ls-files -co --exclude-standard     # sem git, liste a pasta
```

Não proponha de novo a linha que já existe e está em dia.

**A biblioteca do usuário** é a pasta dele, fora do projeto, com código que ele reaproveita. Não a
procure no computador: a pergunta por ela está no passo 3. Com o caminho, leia só essa pasta e escreva a
linha a partir de `~/` (`~/biblioteca/texto.py`): o caminho inteiro levaria o nome de usuário da máquina ao
git. Se a pasta fica fora da pasta pessoal, diga que a linha não valeria noutra máquina e pergunte se entra
assim mesmo.

### Num jogo do Roblox sem Rojo (o extra Roblox)

O código mora no place, e não em arquivos. Com o jogo aberto no Studio, ache os ModuleScripts pelo Studio
MCP (`list_roblox_studios`, para o `studio_id`; `script_search` ou `search_game_tree`) e leia cada um com o
`script_read`. O caminho da linha é o do Studio, com pontos:

```markdown
- `game.ReplicatedStorage.Moedas` `function Moedas.somar(` — soma e formata as moedas do jogador.
```

Deixe de fora a pasta `GolemTestes`. A régua não lê o place e não avisa quando essa linha envelhece: a
lista só se refaz a pedido. Por isso, para cada linha `game.…` que já existe, confira pelo `script_read` se o
script e os trechos continuam lá; a que não bate vai ao passo 3 como linha velha. Se o Studio não responde,
diga e pare, em vez de escrever de memória (`${CLAUDE_SKILL_DIR}/../../../docs/guia-roblox.md`, "Quando algo
não responde").

## 3. Propor

Pergunte com botões (no Claude Code, a ferramenta de pergunta; onde não houver, em texto numerado). As
linhas propostas vão **dentro do texto da pergunta**, numeradas e no formato em que serão gravadas, até
dez por pergunta: um texto à parte, antes dela, se perde. A linha velha vai com o antes e o depois.

- **"Gravo estas linhas no catálogo?"**
  - "Gravar todas";
  - "Nenhuma destas";
  - no texto: "Para escolher, responda com os números ou com a correção."
- **"Você tem uma pasta de biblioteca sua, fora deste projeto?"**, uma vez, na mesma chamada da primeira
  pergunta acima, e só quando ele pede o catálogo inteiro e nenhuma linha começa por `~/`:
  - "Não tenho";
  - "Tenho", com "responda com o caminho" na descrição. Leia só essa pasta e proponha as linhas dela em
    outra pergunta. Sem o caminho, peça-o.

O projeto não tem nada a propor? Faça só a pergunta da biblioteca. Sem ela também, diga por quê e não crie o
arquivo.

## 4. Gravar

Só as aprovadas, com o texto que ele corrigiu. Sem o arquivo, crie-o com este começo:

```markdown
# Catálogo

O que este projeto já tem e dá para reaproveitar, uma linha por módulo: o caminho, trechos da interface e
o que ele faz. Antes de criar um módulo, procure aqui (`grep -i "<palavra>" docs/catalogo.md`). Quem põe em
dia é a skill `catalogo`; a régua avisa da linha que envelheceu.

```

Rode de novo o `--conferir` do passo 1. Um `AVISO` de `docs/catalogo.md` numa linha nova é erro seu: o
trecho não foi copiado como está. Corrija e rode outra vez.

## 5. Fechar

Diga, em palavras simples:
- quantas linhas entraram, mudaram ou saíram, com o antes e o depois das que mudaram;
- onde gravou, com o link do `docs/catalogo.md`, e que o commit é dele;
- como desfazer: "peça 'tire uma linha do catálogo'" para a que entrou; para a que mudou ou saiu, "peça
  'ponha isto no catálogo'", com o texto de antes, que está aqui em cima;
- **num jogo do Roblox sem Rojo**, que a lista pode envelhecer sem aviso, e que para refazê-la basta pedir
  "atualize o catálogo" com o jogo aberto no Studio;
- **sem Python**, que a régua não rodou.
