# Guia de configuração do Golem

O Golem trabalha conforme o `golem.toml`: o da raiz do projeto ou, no Golem central, o do
`~/Golem` (que vale em todos os projetos), com o do projeto, se houver, por cima, linha a linha. Sem
nenhum, vale a receita `economico`. O jeito mais fácil de mudar é pedir **"configurar o Golem"** e
responder aos botões: a skill `configurar` escreve o arquivo e roda o `aplicar`. A configuração nova vale numa conversa
nova.

## As três receitas

As receitas são os recomendados do kit. Cada linha escrita no `golem.toml` vale mais que a receita.

| Chave | `so-eu` | `economico` (o padrão) | `completo` (o fluxo de várias conversas) |
|---|---|---|---|
| `revisor` | `nunca` | `sempre` | `sempre` |
| `revisor_quando` | `por_fase` | `por_fase` | `por_grupo` |
| `modelo_revisor` | `sonnet` | `sonnet` | `opus` |
| `validador` | `nunca` | `nunca` | `sempre` |
| `modelo_validador` | `opus` | `opus` | `opus` |
| `guardiao` | `nunca` | `nunca` | `sempre` |
| `parar_a_cada_parte` | `sempre` | `sempre` | `nunca` |
| `conversas` | `uma` | `uma` | `papeis` |
| `gancho` | `ligado` | `ligado` | `ligado` |
| `gancho_teto` | `2` | `2` | `4` |
| `agents_teto` | `3000` | `3000` | `3000` |

- **`so-eu`:** para quem não quer revisão. Nenhuma conversa extra.
- **`economico`:** o padrão, pensado para o plano Pro. Uma conversa extra por fase: um revisor no
  Sonnet sobre o que a fase inteira mudou.
- **`completo`:** o fluxo do projeto de origem do kit. Numa fase de 3 partes, até 7 conversas
  extras: revisor e validador a cada parte, e o guardião.

## O que cada chave faz, e o que custa

- **`revisor`** (`sempre`, `perguntar`, `nunca`): um subagente que lê o que foi feito contra a spec
  e as regras. Cada rodada é uma conversa extra: com o validador, é o maior custo medido do kit
  (`docs/plano-produto.md`, seção 1.2). Com `perguntar`, o agente pergunta na hora, com botões,
  dizendo o custo.
- **`revisor_quando`** (`por_fase`, `por_grupo`): uma vez, ao fim do último grupo, sobre o diff da
  fase inteira; ou a cada grupo. O validador segue o mesmo quando.
- **`modelo_revisor`, `modelo_validador`** (`sonnet`, `opus`, `haiku`, `inherit`): o modelo do
  subagente. O `inherit` usa o da conversa. A conferir: quais modelos o plano Pro mostra no
  `/model`.
- **`validador`** (`sempre`, `perguntar`, `nunca`): um subagente que roda tudo de novo e tenta
  quebrar o código numa cópia (a mutação). Os comandos do `validation.md` rodam sempre, pela própria
  conversa, com ou sem ele.
- **`guardiao`** (`sempre`, `perguntar`, `nunca`): o revisor de novo, sobre o diff inteiro do PR,
  antes do merge.
- **`parar_a_cada_parte`** (`sempre`, `nunca`): com `sempre`, a implementação para ao fim de cada
  grupo, mostra o que mudou e espera o seu ok. Custa um turno a mais por parte, que relê o contexto
  da conversa (`docs/plano-produto.md`, seção 1.2): bem menos que uma conversa extra.
- **`conversas`** (`uma`, `papeis`): uma conversa só, ou os papéis de
  `docs/operacao-das-conversas.md` (gerente e frentes), que valem quando há várias entregas ao mesmo
  tempo. Cada conversa a mais é uma sessão inteira, com o próprio histórico.
- **`gancho`** (`ligado`, `desligado`): o gancho entrega as lições antes de cada ação. Desligado, as
  lições se buscam à mão em `docs/licoes/`, e as regras de área e o seu estilo, no
  `docs/regras-de-area.md` (o modo sem Python, abaixo).
- **`gancho_teto`** (de 1 a 10): quantas lições novas o gancho entrega por ação. Cada lição custa
  uns 700 bytes, cerca de 190 tokens. Ela traz o caso, o que aconteceu da outra vez, e uma frase (mais uns 80
  tokens por entrega) pede ao agente que o conte a você quando a lição mudar o que ele faz. Nos testes, o
  Sonnet contou; o Opus, quando o gancho lhe entregou a lição; o Haiku, não. Se o agente escreve o arquivo por um
  script no terminal, o gancho não sabe que arquivo mudou e não entrega a lição da área. As regras de
  área vêm no mesmo texto e não contam no teto. Se tudo
  junto passa de 10.000 bytes, os casos saem primeiro; se ainda passa, o agente pode cortar o texto, e o
  gancho põe no topo um aviso que o manda ler o arquivo com o texto inteiro.
- **`agents_teto`** (de 1 em diante): quantas palavras o `AGENTS.md` pode ter antes de a régua
  (`regua.py --gerar` e `--conferir`) avisar. O arquivo entra inteiro em toda conversa. Acima do
  teto, a regra que só vale para quem mexe numa área sai para o `docs/regras-de-area.md` (a skill
  `licao` diz como). O aviso não muda o código de saída da régua.
- **`projetos_para_terceiros`** (`sim`, `nao`; só no `golem.toml` do Golem central, e fora das
  receitas): se você costuma fazer projetos para estúdios ou outras pessoas. A skill `iniciar-sdd`
  pergunta uma vez, no primeiro registro, e grava a linha. Com `sim`, cada registro pergunta se o
  projeto é para terceiros (nada dele sobe ao acervo geral); com `nao`, não pergunta por projeto. Sem a
  linha, vale `nao`, e o próximo registro faz a pergunta geral.
  Num `golem.toml` de projeto, a linha é erro. Não custa nada.
- **`emojis`** (`sim`, `nao`; fora das receitas): se as respostas a você trazem marcadores coloridos,
  com sentido fixo (✅ feito, ⚠️ atenção, 💡 recomendação). Nunca entram em código, commits, PRs nem
  arquivos. A skill `iniciar-sdd` pergunta uma vez, no primeiro registro, e a `configurar` muda depois.
  Sem a linha, vale o padrão do Claude Code. A linha vai ao `AGENTS.md` do projeto: num repositório
  compartilhado, vale também para o agente das outras pessoas. O `sim` custa uns 80 tokens por
  conversa.
- **`riscos`** (`avisar`, `perguntar`; fora das receitas): o que o agente faz quando o seu pedido pode
  perder dado, quebrar o que já funciona ou abrir uma brecha de segurança. Com `avisar`, o padrão, ele faz
  e avisa no fim, com três saídas: corrigir, deixar assim ou pedir a explicação. Com `perguntar`, ele para
  antes de escrever. Nos testes, o Haiku não parou quando o pedido quebrava o que já funcionava (2 de 2):
  ele fez e avisou depois. Num jogo do Roblox, as regras de `docs/regras-de-area.md` acrescentam os riscos da
  plataforma. A linha está sempre no `AGENTS.md`, e custa uns 70 tokens por conversa.

## O que nenhuma receita corta

A spec com entrevista, a sua aprovação, os critérios como comando, as lições e a regra de
simplicidade. Sem revisor nem validador, fica sem a leitura e a prova independentes, mas os comandos
do `validation.md` continuam rodando.

## Mudar à mão

Abra o `golem.toml`, tire o `#` da linha que quiser mudar (ou escreva-a) e rode:

```bash
python3 .claude/golem.py aplicar                          # na cópia (o kit dentro do projeto)
python3 <pasta do kit>/.claude/golem.py aplicar --todos   # no Golem central: todos os projetos
python3 <pasta do kit>/.claude/golem.py aplicar           # no central, só o projeto da pasta
```

No Golem central, o `golem.toml` é o de `~/Golem`, e vale em todos os projetos; o `golem.toml` de um
projeto, se houver, vale por cima, linha a linha, e o `aplicar --todos` refaz o bloco de cada projeto do
registro. O `python3 <pasta do kit>/.claude/golem.py onde`, rodado num projeto, diz de onde vem cada
linha.

No Windows, `python` ou `py -3` no lugar de `python3`. Um valor errado faz o `aplicar` parar sem
escrever nada e dizer a linha. O `aplicar` escreve o bloco "Como o Golem trabalha aqui" do
`AGENTS.md` e, na cópia, o `model:` dos agentes (no plugin, o modelo vai na chamada, como diz o
bloco); não edite esses trechos à mão (sem Python, o `aplicar` fica
pendente: veja a skill `configurar`).

```toml
# golem.toml: como o Golem trabalha neste projeto.
# O jeito mais fácil de mudar: peça "configurar o Golem" e responda aos botões.
receita = "economico"            # so-eu | economico | completo

# Opcional. Cada linha abaixo vale mais que a receita; tire o # da que quiser mudar.
# revisor          = "perguntar"   # sempre | perguntar | nunca
# revisor_quando   = "por_fase"    # por_fase | por_grupo
# modelo_revisor   = "sonnet"      # sonnet | opus | haiku | inherit
# validador        = "nunca"       # sempre | perguntar | nunca
# modelo_validador = "opus"
# guardiao         = "nunca"       # sempre | perguntar | nunca
# parar_a_cada_parte = "sempre"    # sempre | nunca
# conversas        = "uma"         # uma | papeis
# gancho           = "ligado"      # ligado | desligado (máquina sem Python)
# gancho_teto      = 2             # lições novas por ação, de 1 a 10
# agents_teto      = 3000          # palavras do AGENTS.md antes do aviso da régua
# emojis           = "sim"         # sim | nao (marcadores coloridos nas respostas a você)
# riscos           = "perguntar"   # avisar (o padrão) | perguntar (para antes de um pedido com risco)
```

## Sem Python

Escrever o `golem.toml` não precisa de Python; aplicá-lo, sim. Sem Python, a linha
`gancho = "desligado"` vale assim mesmo: o gancho a lê em `sh` e para de avisar a cada ação. A dos
riscos também vale, no projeto aberto: a skill `configurar` a troca à mão no `AGENTS.md`. O resto
da configuração fica escrito, esperando um Python para o `aplicar`. Para achar ou instalar um
Python, peça o diagnóstico do Golem.
