---
name: configurar
description: Configura como o Golem trabalha neste projeto e quanto ele gasta. Pergunta com botões a receita (so-eu, economico ou completo), o revisor, se a implementação para a cada parte, se as respostas trazem emojis e o que fazer diante de um risco, escreve o golem.toml e roda o golem aplicar. Use quando o usuário disser "configurar o Golem", "mudar a receita", "quero gastar menos", "não quero o revisor", "parar a cada parte", "quero respostas com emojis", "tire a minha escolha dos emojis", "quero que o Golem pergunte antes quando houver risco" ou invocar /configurar.
license: "MIT. © 2026 Rodrigo Anciães Patelli. Golem SDD, https://github.com/RodrigoAnciaes/golem-sdd (texto em .claude/LICENSE)"
---

# Configurar o Golem

**Lê:** o `golem.toml` da raiz (no Golem central, também o do central), se existir, e a linha
`python` do `golem.local.toml`.
**Escreve:** o `golem.toml` da raiz (no Golem central, o do central, que vale em todos os projetos). Pelo `aplicar`, escreve também o bloco "Como o Golem trabalha
aqui" do `AGENTS.md` e o `model:` dos agentes `revisor` e `validador`. Sem Python, troca à mão
nesse bloco só a linha "Riscos" e, com o modo sem Python aceito, a do gancho.
**Decide:** nada sozinha. Pergunta, mostra o arquivo e só grava depois do ok. O commit é do
usuário.

As receitas, cada chave e o que ela custa estão em `${CLAUDE_SKILL_DIR}/../../../docs/guia-configuracao.md`. Abra o guia só se o
usuário perguntar algo que esta skill não responde.

## 1. Ver o que já existe

Primeiro, o modo: no Golem central (o plugin), a configuração se faz uma vez, no `golem.toml` do
central, e vale em todos os projetos; o `golem.toml` do projeto só existe para o que o usuário
pediu "só neste projeto", e ali a linha dele ganha. Na cópia (o kit dentro do projeto), é o `golem.toml` da raiz, como sempre. Sem Python também
funciona:

```bash
KIT=$(cd "${CLAUDE_SKILL_DIR}/../../.." && pwd)
[ -f "$KIT/.claude/golem.py" ] || echo "ERRO: não achei o kit em $KIT; use a pasta de 'Base directory for this skill', três níveis acima"
raiz=$(cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" && pwd)
if [ -f "$KIT/.claude-plugin/plugin.json" ] && [ "$KIT" != "$raiz" ]; then
    echo "modo plugin; central: ${GOLEM_CENTRAL:-$HOME/Golem}"
else
    echo "modo cópia: o kit mora no próprio projeto"
fi
```

Se a primeira linha disser `ERRO`, pare: sem o kit, o modo sai errado.

```bash
cat golem.toml 2>/dev/null || echo "sem golem.toml neste projeto"
cat "${GOLEM_CENTRAL:-$HOME/Golem}/golem.toml" 2>/dev/null   # só no modo plugin, como o de baixo
cat "${GOLEM_CENTRAL:-$HOME/Golem}/projetos.md" 2>/dev/null  # os projetos registrados
```

No modo plugin, grave no `golem.toml` do central, salvo se o usuário pedir "só neste projeto"; diga no
texto da primeira pergunta em qual dos dois arquivos vai gravar e que ele pode responder "só neste
projeto". Sem nenhum dos dois, vale a receita `economico`.

**Num projeto registrado, nunca na pasta do central** (ali o `golem.toml` é o próprio central): se o
`golem.toml` do projeto já tem a linha `receita`, `revisor`, `parar_a_cada_parte`, `emojis` ou `riscos`,
ela ganha da do central. Siga como no "só neste projeto", e diga isso na primeira pergunta. Se ele pedir "em todos",
grave no central e diga, na pergunta de gravar, que linhas deste projeto continuam valendo aqui.

Se o arquivo existe, ponha-o inteiro no texto da primeira pergunta do passo 2: um texto à parte,
entre a leitura e a pergunta, se perde (lição `o-aviso-entre-duas-perguntas-fica-no-raciocinio`).
As linhas das chaves que esta skill não pergunta (todas, menos
`receita`, `revisor`, `parar_a_cada_parte`, `emojis` e `riscos`) ficam como estão.

A linha `emojis` vale já nas mensagens desta skill: a pasta do central não tem `AGENTS.md` que a traga.
Com `"sim"`, use marcadores (✅ feito, ❌ falhou, ⚠️ atenção, 💡 recomendação, ❓ espera resposta), um
por item que merece atenção, e nunca em arquivo. Com `"nao"`, nenhum emoji. Sem a linha, fale como
sempre. A resposta nova, do passo 2, já vale na mensagem final.

## 2. Perguntar

Pergunte com botões (no Claude Code, a ferramenta de pergunta), em duas chamadas: primeiro a
receita, sozinha; depois as outras quatro, já sabendo a receita. Onde não houver botões, faça em texto
numerado. Cada opção tem um rótulo curto ("Sempre") e o resto na descrição. A recomendada vem
primeiro.

**Nunca ofereça "o da receita"**: quem configura pela primeira vez não sabe o que a receita faz.
Diga o valor por extenso e de qual receita ele vem, pela tabela do guia.

1. **"Como o Golem deve trabalhar neste projeto?"** (no Golem central, "em todos os seus projetos?",
   salvo com o "só neste projeto")
   - `economico` (recomendado): um revisor, no Sonnet, uma vez por fase; para ao fim de cada parte
     para o seu ok;
   - `so-eu`: nenhuma conversa extra; ninguém além desta conversa lê o que foi feito; para ao fim
     de cada parte para o seu ok;
   - `completo`: revisor e validador, no Opus, a cada parte, mais o guardião antes do merge (até 7
     conversas extras numa fase de 3 partes); segue sem parar.
2. **"O revisor, uma conversa extra que lê o que foi feito:"** as três opções, com a da receita
   escolhida primeiro e marcada como recomendada. Na `economico`, por exemplo:
   - "Sempre": uma vez por fase, no Sonnet (recomendado: é o que a `economico` faz);
   - "Perguntar na hora": antes de rodar, pergunta com botões (abre 1 conversa extra se você
     aceitar);
   - "Nunca": "O revisor não roda. Sem revisão, ninguém além desta conversa lê o que foi feito; os
     comandos do `validation.md` continuam rodando."

   A descrição do "Nunca" é o aviso do que fica sem revisão, e vai inteira no botão, não num texto
   à parte. Ela segue o `golem.toml` que vai sair: com o validador e o guardião em `nunca` (a
   `so-eu`, a `economico`), é a frase acima; senão (a `completo`), é "O revisor não roda;
   continuam" e cada um dos dois que não está em `nunca`, com o quando da tabela do guia: o
   validador "a cada parte" ou "uma vez por fase", pelo `revisor_quando`, e o guardião "antes do
   merge"; em `perguntar`, acrescente "se você aceitar". Na `completo`, o "Sempre" é "a cada parte,
   no Opus"; na `so-eu`, a recomendada é o "Nunca".
3. **"Parar ao fim de cada parte para você aprovar?"** do mesmo jeito: "Sim", para e espera o seu
   ok (recomendado: é o que a `economico` faz), e "Não", segue sem parar; na `completo`, a
   recomendada é o "Não".
4. **"Como você prefere as respostas?"**, com "Com marcadores coloridos (✅ ⚠️ 💡)" e "Só texto". Os
   rótulos são esses, inteiros, com os três marcadores no primeiro. Nenhuma é recomendada: é gosto. Na
   descrição das duas: "Só nas respostas a você; nunca em código, commits nem arquivos."
5. **"Quando o seu pedido tiver um risco (perder dado, quebrar o que já funciona ou abrir uma brecha de
   segurança), o que o Golem faz?"**
   - "Faz e avisa (Recomendado)": faz o que você pediu e avisa no fim, com as saídas: corrigir, deixar
     assim ou pedir a explicação;
   - "Para e pergunta antes": não escreve nada até você responder.

Se já há uma linha `revisor`, `parar_a_cada_parte`, `emojis` ou `riscos`, ponha "(o atual)" no fim do rótulo do valor que
vale agora (a linha do projeto ganha da do central). Não há opção "manter": o valor atual já é uma das
opções.

Com o pedido "tire a minha escolha dos emojis", pule as perguntas: a mudança é apagar a linha `emojis`
do arquivo em que ela está (com as duas, a do projeto, salvo se ele pedir em todos). Siga ao ok do passo
3 e ao `aplicar`.

A escolha é do usuário.

## 3. Escrever o `golem.toml`

Escreva a `receita` e só as linhas que diferem dela: o `revisor`, se a resposta for diferente do
valor da receita; o `parar_a_cada_parte` (`sempre` para sim, `nunca` para não), pela mesma regra.
Uma linha `revisor` ou `parar_a_cada_parte` que já existia sai quando a resposta é o valor da
receita. A `emojis` não vem da receita: escreva sempre a linha, `"sim"` (com marcadores) ou `"nao"` (só
texto). A `riscos` também não vem da receita, mas tem um padrão, `"avisar"`: escreva a linha só para
`"perguntar"` ("Para e pergunta antes"), e tire a que existia quando a resposta é o padrão.
A exceção é o "só neste projeto": com `"perguntar"` no central, "Faz e avisa" grava `riscos = "avisar"`.
Com o "só neste projeto", compare cada uma das cinco, também a `receita`, com o que valeria sem ela,
que é a linha do central, se há, e só depois a receita (sem nenhuma, a `economico`) ou o padrão da
`riscos`: escreva a que for
diferente, e tire a que for igual.
Mantenha as linhas das outras chaves e os comentários que já existiam. A tabela das receitas está no
guia.

```toml
# golem.toml: como o Golem trabalha neste projeto.
# O jeito mais fácil de mudar: peça "configurar o Golem" e responda aos botões.
receita = "economico"            # so-eu | economico | completo
```

Se as respostas não mudam nada no arquivo, não grave nem peça o ok: siga aos passos 4 e 5, porque o
`aplicar` pode estar pendente, e diga na mensagem final que a configuração já era essa (e, com o
"em todos", que linhas deste projeto continuam valendo aqui).

Senão, peça o ok com botões ("Gravar e aplicar" ou "Não gravar"). Tudo o que ele precisa ler vai
dentro do texto da própria pergunta, porque um texto à parte, antes dela, se perde. Nesta ordem:

1. **o que muda, em palavras simples**, uma linha por mudança, com o antes e o depois. O "hoje" é o que
   vale agora, venha da linha ou da receita (no "em todos", o que vale pelo central). Sem nome de chave. Por exemplo:
   - "O revisor: hoje roda uma vez por fase → passa a não rodar";
   - "As respostas: hoje com marcadores coloridos → passam a só texto" (sem a linha `emojis`, o "hoje" é
     "do jeito padrão do Claude Code"; sem a `riscos`, "faz e avisa");
2. **onde grava e para quem vale:** o caminho inteiro do `golem.toml`, e "vale nos seus N projetos" (as
   linhas do `projetos.md` do central; sem nenhuma, "nos projetos que você registrar") ou "só neste
   projeto";
3. **o arquivo inteiro**, com os comentários, depois da frase "Gravo este `golem.toml` e rodo o `golem
   aplicar`?". O resumo do item 1 não o substitui.

Grave só depois do ok.

## 4. Achar o Python

O `aplicar` precisa de um Python 3.8+. Procure na ordem do gancho (o `gancho.sh` do kit): a
linha `python` do `golem.local.toml`, o `.venv` da raiz e o da pasta principal, o PATH e os lugares
do instalador do Windows. No modo plugin (o passo 1), a linha `python` do `golem.local.toml` do
central vem depois da do projeto e da pasta principal, antes dos `.venv`.

```bash
principal=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
grep -h '^[[:space:]]*python[[:space:]]*=' golem.local.toml "$principal/golem.local.toml" \
    "${GOLEM_CENTRAL:-$HOME/Golem}/golem.local.toml" 2>/dev/null   # o último, só no modo plugin
ls .venv/Scripts/python.exe .venv/bin/python \
   "$principal"/.venv/Scripts/python.exe "$principal"/.venv/bin/python 2>/dev/null
command -v python3 python py
ls "$LOCALAPPDATA"/Programs/Python/Python3*/python.exe \
   "$LOCALAPPDATA"/Programs/Python/Launcher/py.exe \
   "$PROGRAMFILES"/Python3*/python.exe 2>/dev/null
```

Rode em cada candidato o teste do passo 4 da skill `diagnostico` (para o `py`, com `-3`). O `PY` é
o caminho que o primeiro a passar imprime (o `sys.executable`), e não o nome do candidato: assim o
`"$PY"` do passo 5 funciona também quando quem achou foi o `py -3`.

**Sem nenhum Python:** faça a pergunta do Python da skill `diagnostico`, passos 2 a 6, sem a oferta
do modo sem Python do passo 6 (ela vem aqui, uma vez só). Se ainda não houver Python:
- o `golem.toml` fica escrito;
- a escolha dos riscos não espera o `aplicar`: no bloco do `AGENTS.md` do projeto aberto, troque à mão a
  linha "Riscos" pela do valor que vale ali (a do projeto ganha da do central), uma destas duas, que são as
  que o `aplicar` gera. Se o bloco é de antes dela, acrescente-a depois da linha do gancho. Na pasta do
  central não há `AGENTS.md`: não crie um, e diga que a escolha só chega aos projetos com o `aplicar`.

  ```markdown
  - **Riscos:** avisar: o pedido perde dado, quebra o que funciona ou abre uma brecha? Faça-o e avise no fim da mensagem, com três saídas: corrigir, deixar assim, me explica (você explica o risco).
  - **Riscos:** perguntar: o pedido perde dado, quebra o que funciona ou abre uma brecha? Pare antes de escrever e pergunte, com três saídas: corrigir, fazer assim mesmo, me explica (você explica o risco). Vale também onde uma regra de área diz "avisar e deixar".
  ```

- ofereça o modo sem Python, com botões ("Desligar o gancho das lições?", sim ou não), e ponha no
  texto da própria pergunta que o `aplicar` fica pendente e que o resto do bloco do `AGENTS.md` continua
  com a configuração anterior até o `aplicar` rodar numa máquina com Python. Com o sim,
  ponha `gancho = "desligado"` no `golem.toml`. Isso vale já, sem Python: o gancho para de avisar a
  cada ação, e as lições e as regras de área passam a ser buscadas à mão (`docs/licoes/` e
  `docs/regras-de-area.md`). Troque também, à mão, no
  bloco do `AGENTS.md`, só a linha do gancho pela que o `aplicar` gera (o texto está no passo 6 da
  skill `diagnostico`): sem isso, o bloco continua dizendo "ligado" a cada turno;
- feche com o que mudou, onde gravou (também o `AGENTS.md`, se trocou uma linha dele: o commit é do
  usuário) e como voltar, como no passo 5. Diga que vale numa conversa nova e que o resto do
  bloco do `AGENTS.md` (e, no central, o dos outros projetos) ainda tem a configuração anterior.

## 5. Aplicar

```bash
"$PY" "${CLAUDE_SKILL_DIR}/../../golem.py" aplicar            # na cópia, ou com "só neste projeto"
"$PY" "${CLAUDE_SKILL_DIR}/../../golem.py" aplicar --todos    # no plugin, com a configuração do central
"$PY" "${CLAUDE_SKILL_DIR}/../../golem.py" onde               # de onde vem cada linha agora
```

- Se nada foi gravado, diga o que o passo 3 manda e o que o `aplicar` escreveu, se escreveu: os
  itens da conversa nova e do antes e depois não valem.
- Mostre a saída. Se vier `ERRO`, corrija o `golem.toml` com o usuário, e a linha que ele cita vai
  no texto da pergunta de correção.
- Diga que a configuração nova vale numa **conversa nova**: o `AGENTS.md` desta já foi lido.
- Diga o que mudou, com as mesmas linhas de antes e depois da pergunta de gravar; onde gravou (o
  caminho inteiro do `golem.toml`); e como voltar, com o pedido e o valor de antes: "Para voltar, peça
  'configurar o Golem' e escolha 'Sempre' no revisor". Se antes não havia a linha `emojis`, voltar é
  apagá-la: "peça 'tire a minha escolha dos emojis'". O central fica, normalmente, fora do git: não diga
  "volte pelo git".
- Se a saída do `aplicar` lista o `AGENTS.md` (e, na cópia, os agentes) de algum projeto, diga quais, e
  que o commit em cada um é dele. No plugin, mostre a saída do `onde`: ela diz, linha por linha, o que
  vale do central e o que vale do projeto.
