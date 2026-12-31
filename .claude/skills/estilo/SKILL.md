---
name: estilo
description: Aprende o estilo de código do usuário com 3 a 5 programas que ele escolhe e propõe regras curtas, cada uma com um exemplo do código dele. O usuário aprova uma por uma, e as aprovadas vão ao docs/regras-de-area.md, que o gancho entrega a quem mexe em código. Também muda, tira ou põe de volta uma regra. Use quando o usuário disser "aprenda o meu estilo", "escreva do meu jeito", "quero o código com a minha cara", "mude uma regra de estilo", "tire uma regra de estilo", "ponha de volta esta regra de estilo" ou invocar /estilo.
license: "MIT. © 2026 Rodrigo Anciães Patelli. Golem SDD, https://github.com/RodrigoAnciaes/golem-sdd (texto em .claude/LICENSE)"
---

# Aprender o estilo do usuário

**Lê:** só os programas que o usuário apontar, o `docs/regras-de-area.md` e a configuração do formatador, se o
projeto já tem um.
**Escreve:** o `docs/regras-de-area.md`, só com as regras aprovadas; e, com o ok, um ajuste na configuração
desse formatador. Nunca muda os programas lidos.
**Decide:** o que propor. Quem diz se é regra é o usuário, uma por uma. O commit é dele.

As perguntas vão com botões (no Claude Code, a ferramenta de pergunta; onde não houver, em texto
numerado). O que ele precisa ler para responder vai **dentro do texto da pergunta**: um texto à parte,
antes dela, se perde.

**O pedido é mudar, tirar ou pôr de volta uma regra?** Vá direto ao passo 6.

## 1. Quais programas

Peça os caminhos de 3 a 5 programas que ele gosta de como ficaram, deste projeto ou de outra pasta, se ele
ainda não os disse. **Não procure código no computador nem sugira arquivos por conta própria.**

- **Um caminho não existe:** diga qual e pergunte o certo.
- **Só 1 ou 2:** siga, e avise na primeira pergunta que as regras têm menos base.
- **Nenhum:** pare, e diga que é só pedir de novo quando houver código.

**Num jogo do Roblox sem Rojo (o extra Roblox)**, os programas são scripts do place, pelo caminho do
Studio (`game.ServerScriptService.Loja`): leia-os pelo Studio MCP, com o jogo aberto (`list_roblox_studios`,
para o `studio_id`, e `script_read`). Se o Studio não responde, diga e pare.

## 2. Ler

Leia inteiros esses arquivos, e nenhum outro arquivo de código. Procure o que ele faz sempre do mesmo jeito:

- os nomes (funções, variáveis, arquivos) e a língua deles;
- como o arquivo se organiza, e o tamanho das funções;
- como trata erro, e se anota os tipos (num jogo do Roblox, também o `--!strict`);
- a língua e o jeito dos comentários.

**É candidato a regra** o que se repete em pelo menos dois programas **da mesma linguagem**; com um só
daquela linguagem, em três lugares dele. A diferença entre duas linguagens não é contradição. A regra que só
vale numa diz qual ("Em Python, …").

**Não é regra de estilo:**
- **o risco:** o que quebra ou abre uma brecha (uma senha no código, um erro engolido), mesmo que ele o faça
  sempre. Na dúvida entre gosto e risco, é risco. Guarde para o fecho;
- **a formatação pura** (espaços, aspas, largura da linha). Se o projeto já tem um formatador configurado,
  proponha, com uma pergunta, o ajuste no arquivo de configuração dele, com o antes e o depois. Se não tem,
  não instale nada e não grave regra;
- **o que todo código da linguagem já faz:** a regra que não muda nada só gasta espaço.

**Nenhum candidato, ou nenhuma aprovada?** Não crie o arquivo e vá ao passo 7: diga o que olhou e os riscos.

## 3. Ver as regras que já existem

```bash
cat docs/regras-de-area.md 2>/dev/null || echo "sem regras de área ainda"
```

As de estilo são as que têm a linha `tipo: gosto`. As outras, como as de riscos do Roblox, não se mexem.

- **Não proponha de novo** a que já está gravada. A candidata que contradiz uma gravada vira uma pergunta de
  mudança, com o antes e o depois.
- **O número da nova** é o maior do arquivo inteiro mais um, sem reaproveitar o de uma que saiu.
- **Cabem 7 regras de estilo por projeto**, cada uma com até **350 bytes**, do título ao fim: acima disso, o
  texto do gancho pode chegar cortado ao agente. Sete é o teto, não a meta: proponha primeiro as que mais se
  repetem, e não complete com uma fraca. Sem vaga, pergunte qual das gravadas sai, ou se a nova fica de fora:
  as 7 vão numeradas no texto da pergunta, e ele responde com o número.

## 4. Preparar cada regra e perguntar

Antes da pergunta, escreva a regra no formato do passo 5 e confira:

1. **o exemplo** é uma linha só, e está no arquivo, no número que você cita;
2. **cada afirmação da regra**, uma por uma: conte os casos a favor e os que a contrariam, só nos arquivos que
   ele apontou. A busca leva o caminho de cada um, nunca a pasta: ela leria os vizinhos (no Studio, conte no
   texto do `script_read`). Fica só a que cumpre o passo 2 e tem os contrários em minoria; a outra sai do
   texto. **Um programa segue um jeito, e outro, o outro?** É contradição, mesmo no empate: não corte nenhum,
   e a pergunta mostra os dois. A conta é de casos que você listou, com o exemplo entre os que seguem. Se só
   dá para dizer "uns" ou "cerca de", não proponha;
3. **nada que não possa ir ao git**, no título, no texto e no exemplo: nome de cliente, de pessoa ou de outro
   projeto, senha, chave ou token. Se a linha traz um, use outra;
4. **o tamanho**, porque a letra com acento vale 2 bytes. Passou de 350, encurte agora:

```bash
wc -c <<'FIM'
<a regra inteira, do título ao fim>
FIM
```

**Uma pergunta por regra**, com o título, o texto e o exemplo como vão ser gravados, e o `arquivo:linha` e
a contagem só para ele conferir:

> **Função começa por verbo.** Em Python, o nome da função começa por um verbo.
> Exemplo: `def calcular_total(itens):` (está em `app/pedidos.py:12`; 14 funções seguem, 2 não)

- "É assim": grava;
- "Não é regra": descarta;
- ele também pode escrever a correção. Vale o texto dele, se não for risco (passo 2), com a mesma
  conferência, mas sem a 2 nem a contagem: o que ele escreveu vale mais. **O exemplo tem de seguir o texto
  dele:** se o de antes não segue, troque-o por uma linha dos programas que siga. Não há nenhuma? Diga isso e
  use a que ele escreveu, ou peça uma a ele; ela se grava sem arquivo. Se mudar o exemplo ou uma palavra que seja, para
  caber ou para tirar um nome, pergunte de novo com o texto final. **O que se grava é sempre o que ele leu e
  aprovou.**

**Quando os programas se contradizem**, a pergunta mostra os dois jeitos, também o que é minoria, cada um com
o seu exemplo e a sua contagem, e os botões são os dois e "Nenhum é regra".

## 5. Gravar

Só as aprovadas, neste formato, no fim do `docs/regras-de-area.md`:

```markdown
## Regra 8 — Função começa por verbo
areas: codigo
tipo: gosto

Em Python, o nome da função começa por um verbo.
Exemplo: `def calcular_total(itens):` (`app/pedidos.py`)
```

- O título leva travessão (—). A linha `tipo: gosto` fica logo abaixo da `areas:`, sem linha em branco no
  meio: é ela que diz ao agente que isto é gosto, e não risco.
- **O exemplo de um programa deste projeto** leva o arquivo, sem o número da linha, que envelheceria.
- **O exemplo de outra pasta** leva só a linha de código, sem o caminho e sem o nome do outro projeto.
- Cada regra se basta: a introdução do arquivo não chega ao agente.

Sem o arquivo, crie-o com um título e esta linha: "As regras que só valem para quem mexe numa área; o gancho
entrega cada uma a quem a toca." Depois, confira:

```bash
python3 "${CLAUDE_SKILL_DIR}/../../regua.py" --conferir     # no Windows, python ou py -3
```

Um erro ou um `AVISO` de `docs/regras-de-area.md` numa regra que você gravou se corrige já; se a correção muda
o texto aprovado, pergunte de novo. **Sem Python** (nenhum Python 3.8+ que rode, conferido como na skill
`diagnostico`), grave do mesmo jeito.

## 6. Mudar, tirar ou pôr de volta uma regra

1. **Para mudar ou tirar,** leia as que têm `tipo: gosto`. Não há nenhuma? Diga isso e pare. Se ele não disse
   qual, pergunte, com o texto de cada uma, numerado, dentro da pergunta.
2. **Tirar:** apague só o bloco dela, do `## Regra N` até o próximo título ou `---`.
   **Mudar:** proponha o texto novo pelo passo 4, sem a conferência 2 nem a contagem, com um exemplo que siga
   o texto novo, como na correção, e com o antes e o depois na pergunta. Troque-o no lugar, com o mesmo número.
   **Pôr de volta:** grave, como regra nova, o texto que ele trouxer, pelos passos 3 a 5, mesmo que não haja
   outra. Também sem a conferência 2 nem a contagem; e, sem o arquivo do exemplo no texto, não procure a
   linha: basta que seja uma só.
3. Não mexa nas outras, nem no número delas. Rode a régua do passo 5.

## 7. Fechar

Diga, em palavras simples:
- **o que mudou:** cada regra que entrou, mudou ou saiu, e o ajuste do formatador, se houve, com o antes e o
  depois. Da que saiu, o texto inteiro;
- **onde gravou**, com o link do `docs/regras-de-area.md`, que as regras valem só neste projeto e que o
  commit é dele;
- **como desfazer:** a que entrou, "peça 'tire uma regra de estilo'"; a que mudou, "peça 'mude uma regra de
  estilo'", com o texto de antes; a que saiu, "peça 'ponha de volta esta regra de estilo'", com o texto dela;
- **a partir de quando:** na próxima edição de código. A que só mudou de texto, ou saiu, só muda para o
  agente numa conversa nova. Com o gancho das lições desligado, ou sem Python, nenhuma chega sozinha: o agente as lê no
  começo da `implementar-fase`;
- **sem Python**, que a régua não rodou;
- **os riscos que viu**, uma linha cada, com o `arquivo:linha` e o porquê, sem nunca repetir o valor de uma
  senha, chave ou token. Diga que não mexeu neles nem os gravou como estilo, e ofereça corrigir à parte.
