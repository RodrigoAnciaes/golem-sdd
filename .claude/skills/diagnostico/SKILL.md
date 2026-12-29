---
name: diagnostico
description: Faz o gancho das lições achar o Python da máquina. Pergunta ao usuário se ele tem Python e onde, procura nos lugares de costume do Windows, grava o caminho no golem.local.toml da pasta principal (no Golem central, no do central) e testa o gancho. Use quando aparecer o aviso "Gancho das lições falhou (nenhum Python 3.8+ encontrado...)", quando o usuário disser "diagnóstico do Golem", "o gancho não acha o Python", "configurar o Python" ou invocar /diagnostico.
license: "MIT. © 2026 Rodrigo Anciães Patelli. Golem SDD, https://github.com/RodrigoAnciaes/golem-sdd (texto em .claude/LICENSE)"
---

# Diagnóstico do Golem: o Python do gancho

**Lê:** o `golem.local.toml` da pasta principal do repositório (no Golem central, o do central), se
existir.
**Escreve:** a linha `python = '<caminho>'` do `golem.local.toml` da pasta principal (no Golem
central, o do central: um Python só para todos os projetos) e, com o ok do
usuário, a linha `golem.local.toml` no `.gitignore`, se faltar, o índice das lições, se defasado,
e, com o sim ao modo sem Python, a linha `gancho = "desligado"` no `golem.toml` da raiz (que viaja
no git) e a linha do gancho no bloco "Como o Golem trabalha aqui" do `AGENTS.md`. Não instala nada.
**Decide:** nada sozinha. Pergunta antes de procurar, e grava o que achou só depois do ok do
usuário. Esta é a versão mínima: o resto do diagnóstico (o `sh`, o git) fica para depois.

Por que existe: o gancho procura o Python na linha `python`, no `.venv`, no PATH e nos lugares do
instalador do Windows. Fora disso, ele não acha, e o aviso dele diz onde procurou, **não** que a
máquina não tem Python (lição `sem-python-no-path-nao-e-maquina-sem-python`).

## 1. Ver o que já existe

Primeiro, o modo, em `sh` (esta skill roda justamente quando o Python falta):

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

A pasta do central não tem `AGENTS.md`. Rodando nela, leia também como o usuário prefere as respostas:

```bash
grep -E '^[[:space:]]*emojis[[:space:]]*=' "${GOLEM_CENTRAL:-$HOME/Golem}/golem.toml" 2>/dev/null \
    || echo "emojis: sem resposta"
```

Com `"sim"`, use marcadores nas suas mensagens (✅ feito, ❌ falhou, ⚠️ atenção, 💡 recomendação, ❓
espera resposta), um por item que merece atenção, e nunca em arquivo. Com `"nao"`, nenhum emoji. Sem
resposta, fale como sempre.

**No modo plugin**, o `golem.local.toml` desta skill é o do central
(`${GOLEM_CENTRAL:-$HOME/Golem}/golem.local.toml`), fora de qualquer git: leia e grave nele, e pule a
conferência do `.gitignore`. Mostre também a linha `python` do `golem.local.toml` do projeto, se
houver: o gancho a lê antes da do central, e uma linha quebrada ali esconde a do central. Na cópia, siga como está abaixo, pela pasta principal.

```bash
principal=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
grep -Hn '^[[:space:]]*python[[:space:]]*=' "$principal/golem.local.toml" 2>/dev/null
git -C "$principal" check-ignore -q golem.local.toml && echo ignorado || echo "NÃO ignorado"
```

- A pasta principal é a do repositório, e não a do worktree: o `golem.local.toml` não viaja para
  os worktrees, e o gancho o procura lá **se a raiz da sessão não tiver a linha**.
- Se já há uma linha `python` na pasta principal, ponha-a no texto da pergunta do passo 2, com o
  aviso de que ela será substituída no fim.
- Se o arquivo **não** está ignorado pelo git, diga isso no texto da pergunta do passo 2 e, no
  pedido de ok para gravar, proponha também a linha `golem.local.toml` no `.gitignore`. O caminho é
  desta máquina e traz o nome do usuário.

## 2. Perguntar

Pergunte com botões (no Claude Code, a ferramenta de pergunta), ou em texto numerado onde não
houver botões: **"Você tem Python instalado nesta máquina?"**

1. Sim, e sei onde
2. Sim, mas não sei onde
3. Não sei
4. Não

## 3. Agir conforme a resposta

| Resposta | O que fazer |
|---|---|
| Sim, e sei onde | Peça o caminho do `python.exe` (ou do `python`). Tire as aspas duplas, se ele colar com elas. Se o caminho tiver aspa simples (`'`), recuse e peça outro: a linha não a aceita. Teste (passo 4). Se rodar, grave (passo 5). Se não rodar, ofereça a busca numa pergunta que diz, no próprio texto, que o caminho não rodou. |
| Sim, mas não sei onde | Procure (passo 4). Peça o ok para gravar com o que achou no texto da pergunta, e grave depois do ok. Se não achar nada, dê o comando de instalação (passo 6). |
| Não sei | O mesmo que a anterior. |
| Não | Faça a mesma busca. Se achar, pergunte: "Achei um em `...`. Quer usar este?". Se não achar, dê o comando de instalação (passo 6). |

## 4. Procurar e testar

Um candidato só vale se rodar um Python 3.8+. O teste imprime o caminho completo do Python que
rodou, e **é esse caminho que se grava**, sempre: o gancho só aceita um arquivo que existe, e não um
nome solto (`python3`) nem um caminho relativo.

```bash
"<candidato>" -c 'import sys; sys.exit(1) if sys.version_info < (3, 8) else print(sys.executable)'
```

Para o `py.exe`, o lançador, ponha `-3` depois do caminho: a linha `python` não leva o `-3`, e por
isso se grava o Python que ele acha, e não o próprio `py.exe`.

A busca olha o PATH e os lugares do instalador oficial do Windows, que costumam ficar fora dele:

```bash
command -v python3 python py
ls "$LOCALAPPDATA"/Programs/Python/Python3*/python.exe \
   "$LOCALAPPDATA"/Programs/Python/Launcher/py.exe \
   "$PROGRAMFILES"/Python3*/python.exe 2>/dev/null
```

- Teste cada um. Um `python` em `WindowsApps` costuma ser o atalho da Microsoft Store, que não
  roda sem o Python da loja instalado: o teste decide.
- Fora do Windows, a busca é só o PATH.

## 5. Gravar

No `golem.local.toml` da pasta principal (no modo plugin, no do central), troque a linha `python`
que já houver. Se o arquivo
existe sem ela, acrescente-a. Se não existe, crie-o com:

```toml
# Gravado pela skill diagnostico do Golem. Fica fora do git: o caminho é desta máquina.
python = 'C:\Users\<usuario>\AppData\Local\Programs\Python\Python312\python.exe'
```

O caminho vai entre **aspas simples**: no TOML, elas guardam a barra invertida do Windows como
está. Aspas duplas tornam o `\U` inválido. Um caminho com aspa simples (`'`) não se grava, venha
ele do usuário ou da busca: o gancho o cortaria nela. Diga isso ao usuário e peça outro Python.

## 6. Nada achado: o comando de instalação

Mostre o comando e peça que o **usuário** o rode no terminal dele. Não o rode você.

```bash
winget install -e --id Python.Python.3.14 --scope user
```

- O número no id muda a cada versão do Python: `winget search Python.Python` lista as que existem.
- O `--scope user` instala só para este usuário, sem pedir administrador. Depois, o passo 4 acha o
  Python novo, onde quer que ele tenha ficado.
- Sem o `winget`, o instalador está em python.org. Fora do Windows, use o do sistema
  (`brew install python`, `sudo apt install python3`).

Depois da instalação, volte ao passo 4.

Se o usuário não quiser instalar agora, ofereça o **modo sem Python**: a linha
`gancho = "desligado"` no `golem.toml` da raiz desliga o gancho e o aviso, e as lições e
as regras de área passam a ser buscadas à mão (`docs/licoes/` e `docs/regras-de-area.md`).
A mudança (a linha e o arquivo em que ela entra) vai no texto da própria oferta. Com o
sim, ponha a linha `gancho = "desligado"` no `golem.toml` da raiz (crie o arquivo se não existir); o resto da
configuração fica como está (`${CLAUDE_SKILL_DIR}/../../../docs/guia-configuracao.md`). Sem Python, o `aplicar` não roda: troque
à mão, no bloco "Como o Golem trabalha aqui" do `AGENTS.md`, só a linha do gancho por esta, que é
a que o `aplicar` gera:

```markdown
- **Gancho das lições:** desligado: antes de editar ou rodar algo, procure o nome dele em `docs/licoes/` e leia o `docs/regras-de-area.md`, se existir.
```

Com o modo sem Python, **pule o passo 7**: o gancho desligado sai vazio sem procurar o Python, e
a saída vazia não diz nada sobre ele. Diga ao usuário que as lições e as regras de área ficam
para buscar à mão (`docs/licoes/` e `docs/regras-de-area.md`). Quando esta pergunta
vem pela skill `configurar`, é ela quem oferece o modo sem Python.

## 7. Testar o gancho

```bash
echo '{"tool_input":{"command":"pytest -q"}}' | sh "${CLAUDE_SKILL_DIR}/../../hooks/gancho.sh"
```

- A entrada vai **sem** `session_id`: assim, o gancho não esconde a lição nem o aviso numa segunda
  rodada.
- Leia o motivo entre parênteses, e não só a palavra "falhou":
  - "nenhum Python 3.8+ encontrado": o gancho ainda não acha o Python. Volte ao passo 2,
    com o motivo no texto da pergunta.
  - "licoes_relevantes.py saiu com código N": o Python foi achado e rodou. Mostre o motivo ao
    usuário; ele fica para o diagnóstico completo.
  - "não achei .claude/hooks/licoes_relevantes.py": o gancho parou antes de procurar o Python, e o
    teste não diz nada sobre ele. Mostre o motivo ao usuário: falta o arquivo do kit.
- Se a saída traz uma lição, ou sai vazia, o Python rodou. Vazia quer dizer só que nenhuma lição
  casa com `pytest` neste projeto.
- Com o Python rodando, confira o índice das lições: `"<o Python gravado>" "${CLAUDE_SKILL_DIR}/../../regua.py"
  --conferir`. Lição escrita enquanto não havia Python fica fora do índice, e o gancho a entrega
  lida do Markdown, com o aviso de índice defasado em toda sessão. Se o `--conferir` acusar, peça
  o ok para regerar, com a saída dele no texto da pergunta. Com o ok, o `git add` das lições e o
  `--gerar`, como na skill `licao`, e diga ao usuário que o índice mudou e que o commit é dele.

## 8. Fechar

Vale também para quem pulou o passo 7. Conte ao usuário:

- o resultado do teste, se ele rodou;
- o que mudou: o valor de antes e o de agora, e em que arquivo (o caminho inteiro);
- como voltar, com o pedido. Do Python: "volte o Python do gancho ao valor de antes" (a linha volta ao
  que era, ou sai, se não havia). Do modo sem Python: "ligue o gancho das lições de novo", que volta as
  duas mudanças, a linha do `golem.toml` e a do bloco do `AGENTS.md`.
