# Golem SDD · © 2026 Rodrigo Anciães Patelli · licença MIT (.claude/LICENSE) · https://github.com/RodrigoAnciaes/golem-sdd
"""Injeta as lições relevantes de docs/licoes/ antes de editar arquivo ou rodar comando.

É um gancho PreToolUse do agente (Claude Code ou Codex). Lê o JSON da ferramenta no stdin, decide
a área pelo caminho do arquivo ou pelo comando, testa os `gatilhos:` de cada lição contra a ação,
e devolve em `additionalContext` o id, o caso (o `gatilho:`, no singular) e a seção "Como perceber
da próxima vez" das lições escolhidas, com a frase que pede ao agente para contar o caso ao usuário.

As entradas que ele entende:
- Claude Code: `tool_input.file_path` (Edit, Write) ou `tool_input.command` (Bash, PowerShell);
- Codex: `tool_name: "Bash"` com `tool_input.command`, como acima; e `tool_name: "apply_patch"`,
  em que `tool_input.command` é o texto do patch: valem só os caminhos do cabeçalho
  (`caminhos_do_patch`), nunca o corpo;
- Studio MCP (o extra Roblox): o `multi_edit` manda o caminho do script em
  `tool_input.file_path` (`game.ServerStorage.Moedas`), lido como o de um arquivo; o
  `execute_luau` manda o Luau em `tool_input.code`, lido como um comando. Num projeto sem o
  servidor do Studio do Roblox, o matcher só casa com o `multi_edit` de outro servidor MCP, e o
  caminho dele se lê como o de um arquivo.

Por que existe: registrar uma armadilha não adianta se nada força a leitura no momento certo.
O agente não relê o acervo antes de cada ação; o gancho entrega o que interessa àquela ação.

Como escolhe:

1. **Lição com `gatilhos:` só é candidata quando um deles casa com a ação**, qualquer que seja
   a área. Cada gatilho é uma expressão regular (sem diferenciar maiúsculas) testada contra o
   caminho do arquivo (absoluto, com `/`) e contra o comando, cru e depois de `sem_texto()`.
   O que vai entre aspas conta para o gatilho, mas não para a área.
2. **Lição sem `gatilhos:` vale pela área** (`POR_CAMINHO`, `EXTENSOES_DE_CODIGO` e `POR_COMANDO`,
   abaixo).
3. A que casou por gatilho vem antes das que vieram só pela área, dentro do mesmo teto.
4. **Cada lição entra uma vez por agente, por sessão.** Sem isso, a mesma lista se repete a
   cada ação da mesma área, e o agente para de ler. O teto (`teto_do_gancho`) vale sobre o que
   é NOVO: a ação seguinte na mesma área entrega as próximas, até esgotar.
5. O sinal sai **inteiro**. Truncar entrega meia verdade, e o agente completa de memória. Quem corta
   é o agente: acima de 10.000 bytes, saem primeiro os casos e a frase deles; se ainda passa, o
   texto abre com um aviso que manda ler o arquivo em que o agente salvou o texto inteiro
   (`LIMITE_DO_AGENTE`).

Dois acervos (fase 4b): o do projeto, em `docs/licoes/` da raiz, e, só no modo plugin (o kit tem
`.claude-plugin/plugin.json` e a raiz é outra pasta), o acervo geral do Golem central, em
`docs/licoes/` da pasta que o `gancho.sh` passa no `GOLEM_CENTRAL`. A escolha é sobre os dois
juntos, no mesmo teto: o gatilho antes da área, e, dentro de cada grupo, o projeto antes do
geral. O id que está no projeto não entra do geral. As gerais saem num bloco próprio, com o sinal
lido do Markdown do geral. Sem a pasta do geral, ou com a sessão aberta no próprio central, um
acervo só.

Regras de área (opcional): se existir `docs/regras-de-area.md`, cada bloco
`## Regra N — Título` seguido de uma linha `areas: a, b` é entregue, inteiro e sem teto (o
corte do agente, no item 5, vale também aqui), a quem toca uma daquelas áreas, também uma vez por
sessão. Sem o arquivo, nada muda. A linha `tipo: gosto`, logo abaixo da `areas:`, marca a regra de
estilo que o usuário aprovou (a skill `estilo`): com alguma delas na entrega, a `FRASE_DO_GOSTO` sai
uma vez, antes das regras.

Degradação, sempre para injetar e nunca para o silêncio, em cada acervo por si (o aviso diz qual):
- índice ilegível ou cortado → varre o Markdown de `docs/licoes/` (com aviso no texto);
- índice legível, mas sem uma lição que está em `docs/licoes/` (escrita sem regerar, ou ainda
  sem `git add`) → ela é lida do Markdown e entra no acervo, e o aviso "índice defasado" sai uma
  vez por sessão e por agente, mesmo que a ação não tenha lição a receber (a marca do geral é
  outra);
- marca da sessão ilegível → injeta sem deduplicar;
- regex de gatilho inválida → é ignorada; se nenhuma da lição presta, ela volta a valer pela
  área. Quem acusa a regex inválida é a régua (`regua.py --gerar` recusa, `--conferir` falha).

Só biblioteca padrão, de propósito: uma dependência a mais é um jeito novo de o gancho morrer
num clone recém-feito.

Para adaptar ao seu projeto: edite `POR_CAMINHO`, `EXTENSOES_DE_CODIGO` e `POR_COMANDO`. As áreas
usadas aqui têm de estar em `AREAS_VALIDAS` do `.claude/regua.py` (há um teste que confere).
"""
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

# Duas raízes (fase 3, o Golem central): os scripts irmãos vêm da posição (`KIT`); os dados (as
# lições, o índice, o `golem.toml`), da raiz do projeto, que o `gancho.sh` passa no
# `CLAUDE_PROJECT_DIR`. Sem a variável (o `.py` rodado direto, como na suíte), a posição.
KIT = Path(__file__).resolve().parents[2]
_PROJETO = os.environ.get("CLAUDE_PROJECT_DIR", "")
RAIZ = Path(_PROJETO).resolve() if _PROJETO and Path(_PROJETO).is_dir() else KIT
INDICE = RAIZ / ".claude" / "indice" / "licoes.yaml"
REGRAS_DE_AREA = RAIZ / "docs" / "regras-de-area.md"


def _mesma_pasta(a: Path, b: Path) -> bool:
    return os.path.normcase(str(a)) == os.path.normcase(str(b))


def acervo_geral():
    """A pasta do Golem central quando o acervo geral conta; None fora disso.

    Conta só no modo plugin (o manifesto no kit e a raiz diferente do kit), com o `GOLEM_CENTRAL`
    que o `gancho.sh` exporta, numa pasta que não é a raiz e que tem `docs/licoes/`. A conferência
    do modo plugin é daqui também: a variável pode vir do ambiente fora dele.
    """
    if not (KIT / ".claude-plugin" / "plugin.json").is_file() or _mesma_pasta(RAIZ, KIT):
        return None
    valor = os.environ.get("GOLEM_CENTRAL", "")
    if not valor:
        return None
    try:
        pasta = Path(valor).resolve()
        if _mesma_pasta(pasta, RAIZ) or not (pasta / "docs" / "licoes").is_dir():
            return None
    except Exception:
        return None
    return pasta


def teto_do_gancho() -> int:
    """Quantas lições NOVAS por injeção: acima disso vira ruído e ninguém lê.

    Vem do `golem.toml` da raiz (a linha `gancho_teto`, ou o da receita), pelo `.claude/golem.py`;
    no modo plugin, com o do central por baixo.
    Sem `golem.toml`, ou com ele com erro, o da receita padrão. Sem o `golem.py` (a `.claude/` não
    foi copiada inteira), o script falha, e o `gancho.sh` avisa.
    """
    sys.dont_write_bytecode = True  # nada de .claude/__pycache__/ no projeto a cada ação
    spec = importlib.util.spec_from_file_location("golem", KIT / ".claude" / "golem.py")
    golem = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(golem)
    return golem.teto_do_gancho(RAIZ)

# Caminho do arquivo -> área (o caminho, com `/`, CONTÉM o trecho). Exemplos: ajuste ao seu
# projeto. A ordem não importa; um caminho pode acender mais de uma área.
POR_CAMINHO = [
    ("src/", "codigo"),
    ("lib/", "codigo"),
    ("tests/", "codigo"),
    ("deploy/", "deploy"),
    ("Dockerfile", "deploy"),
    ("docker-compose", "deploy"),
    ("infra/", "deploy"),
    ("docs/contratos/", "contrato"),
    ("openapi", "contrato"),
    (".github/", "processo"),
    ("specs/", "processo"),
    ("AGENTS.md", "processo"),
    ("CLAUDE.md", "processo"),
    # O extra Roblox: os serviços do place em que mora código, no caminho com pontos do Studio
    # MCP. Com o `game.` na frente, uma pasta comum chamada `Workspace` num caminho de arquivo não
    # acende `codigo`.
    ("game.ServerScriptService", "codigo"),
    ("game.ServerStorage", "codigo"),
    ("game.ReplicatedStorage", "codigo"),
    ("game.ReplicatedFirst", "codigo"),
    ("game.StarterPlayer", "codigo"),
    ("game.StarterGui", "codigo"),
    ("game.Workspace", "codigo"),
]

# A extensão que acende `codigo` em qualquer pasta, sem diferenciar maiúsculas: muito projeto tem o
# código fora de `src/`, `lib/` e `tests/`.
EXTENSOES_DE_CODIGO = frozenset((
    "py js jsx mjs cjs ts tsx vue svelte html css scss java kt scala go rs c h cc cpp hpp cs rb php "
    "swift dart lua luau r jl sql sh ps1 bat"
).split())

# Comando -> áreas. O comando é testado SEM o texto entre aspas e sem corpo de heredoc
# (`sem_texto`): a área sai do que o comando FAZ, não do que ele cita.
POR_COMANDO = [
    (r"\bdocker\b|\bcompose\b|\bkubectl\b|\bhelm\b|\bterraform\b|\bssh\b|\bscp\b", ["deploy"]),
    (r"\bgit\s+(push|merge|rebase|reset|checkout)\b", ["processo"]),
    (r"\bpytest\b|\bpython\b.*-m\s+pytest|\bnpm\s+(run\s+)?test\b", ["processo"]),
    (r"\bcurl\b|\bhttpie\b|\bhttp\s+(get|post|put|patch|delete)\b", ["contrato"]),
    # O Luau do `execute_luau` que cria uma instância ou escreve o texto de um script: o agente
    # também cria scripts assim, sem `multi_edit` e sem caminho (fase 2, verificação manual 1).
    # Com maiúsculas exatas e sem o `==` da comparação. Vale para todo comando (um `grep
    # Instance.new` também acende). Não pega: `:Clone()`, `UpdateSourceAsync`, `["Source"] =`,
    # `Instance.fromExisting`, nem um `Instance.new` entre dois apóstrofos de comentário, que o
    # `sem_texto` apaga como texto entre aspas; nenhum foi visto no uso.
    (r"(?-i:\bInstance\.new\b)|(?-i:\.Source)\s*=(?!=)", ["codigo"]),
]


def campo(texto: str, nome: str) -> str:
    """O valor de um campo de uma linha do frontmatter ('' se não há).

    Como no YAML: entre aspas, vale o que está dentro delas; sem aspas, ` #` em diante é
    comentário. O modelo do README traz `area: codigo   # codigo | deploy | ...`, e sem o corte
    a área lida seria a linha inteira, que não casa com área nenhuma.
    """
    fm = re.match(r"---\s*\n(.*?)\n---", texto, re.S)
    m = re.search(rf"^{nome}:[ \t]*(.*)$", fm.group(1) if fm else texto, re.M)
    if not m:
        return ""
    valor = m.group(1).strip()
    mq = re.match(r'"((?:[^"\\]|\\.)*)"|\'((?:[^\']|\'\')*)\'', valor)
    if mq:
        return mq.group(1) if mq.group(1) is not None else mq.group(2).replace("''", "'")
    return re.split(r"\s+#", valor, maxsplit=1)[0].strip()


def como_perceber(texto: str) -> str:
    """A seção que vale (o sinal observável), INTEIRA.

    Aceita "próxima" e "proxima". Vai até o fim da seção, não até a primeira linha em branco:
    parar no primeiro parágrafo entregava uma fração do sinal sem nenhum `...` para avisar.
    O limite é o próximo rótulo em negrito terminado em dois pontos no começo de linha, um `---`,
    ou o fim do arquivo. Por isso, depois do "Como perceber", atualizações levam rótulo terminado
    em ponto (`**Atualização de AAAA-MM-DD.**`), senão não chegam.
    """
    m = re.search(
        r"\*\*Como perceber da pr[oó]xima vez:\*\*\s*(.*?)"
        r"(?=\n\*\*[A-ZÀ-Úa-z][^:*\n]*:\*\*|\n---\s*\n|\Z)",
        texto, re.S,
    )
    if not m:
        return ""
    # Preserva as quebras: o sinal costuma ser lista numerada, e achatar destrói a estrutura.
    linhas = [l.rstrip() for l in m.group(1).strip().splitlines()]
    return "\n".join(linhas).strip()


def ler_gatilhos(texto: str, nome: str = "gatilhos") -> list:
    """Os itens de `gatilhos:` no frontmatter, como texto. [] = a lição não tem o campo.

    `nome` lê outra lista em bloco do mesmo formato: a régua lê as `refs:` por aqui (fase 4).

    Só a lista em bloco, um item por linha (`  - '\\bgit\\s+push\\b'`). Aspas simples são o jeito
    recomendado (nada é escape lá dentro); aspas duplas seguem os escapes de JSON, que para regex
    são os do YAML; sem aspas, o item vale como está. Como no YAML, ` #` em diante é comentário,
    na linha do campo e na do item (fora das aspas). A régua lê com esta mesma função, então o
    índice e o Markdown não divergem. Item entre aspas malformado sai como `None`: o gancho o
    ignora, e a régua o acusa (como erro nos `gatilhos:`, como aviso nas `refs:`).
    """
    m = re.match(r"---\s*\n(.*?)\n---", texto, re.S)
    if not m:
        return []
    linhas = m.group(1).splitlines()
    inicio = next((i for i, l in enumerate(linhas)
                   if re.match(rf"{re.escape(nome)}:\s*(#.*)?$", l)), None)
    if inicio is None:
        return []
    itens = []
    for linha in linhas[inicio + 1:]:
        mi = re.match(r"\s*-\s+(.*?)\s*$", linha)
        if not mi:
            if linha.strip().startswith("#"):
                continue
            break
        item = mi.group(1)
        if item.startswith("'"):
            mq = re.fullmatch(r"'((?:[^']|'')*)'\s*(?:#.*)?", item)
            itens.append(mq.group(1).replace("''", "'") if mq else None)
        elif item.startswith('"'):
            mq = re.fullmatch(r'("(?:[^"\\]|\\.)*")\s*(?:#.*)?', item)
            try:
                itens.append(json.loads(mq.group(1)) if mq else None)
            except ValueError:
                itens.append(None)
        else:
            # Sem o corte, `\bpush\b  # comentário` virava uma regex que nunca casa: lição muda.
            itens.append(re.split(r"\s+#", item, maxsplit=1)[0])
    return itens


def compilar(gatilhos) -> list:
    """As expressões que compilam. A inválida fica de fora: não pode derrubar o gancho."""
    fora = []
    for g in gatilhos or []:
        try:
            fora.append(re.compile(g, re.I))
        except (re.error, TypeError):
            pass
    return fora


# ------------------------------------------------------------------ o acervo


def do_indice(indice: Path = INDICE):
    """Lê o `.claude/indice/licoes.yaml` de um acervo. Devolve [(id, area, tipo, gatilhos)] ou None se não der.

    Leitor próprio do formato que a régua escreve, de propósito: depender de PyYAML aqui faria
    o gancho morrer num ambiente sem ele. `gatilhos` vem em JSON numa linha só; JSON que não lê
    é índice ilegível, e o gancho cai no Markdown.

    Devolve None também quando o índice está **truncado**: ele declara `total: N` no fim, e se o
    número de entradas lidas não bater, o arquivo está pela metade. Sem essa conferência, um
    índice cortado seria servido como completo, e as lições do pedaço perdido sumiriam caladas.
    """
    try:
        if not indice.is_file():
            return None
        achadas, ident, dados, lidas, total = [], None, {}, 0, None

        def fechar():
            if ident:
                gatilhos = json.loads(dados["gatilhos"]) if "gatilhos" in dados else []
                if not isinstance(gatilhos, list):
                    raise ValueError("gatilhos fora de lista")
                achadas.append((ident, dados.get("area", ""), dados.get("tipo", ""), gatilhos))

        for linha in indice.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^total:\s*(\d+)\s*$", linha)
            if m:
                total = int(m.group(1))
                continue
            if linha.startswith("#") or not linha.strip() or linha.startswith("licoes:"):
                continue
            m = re.match(r"^  ([a-z0-9][a-z0-9-]*):\s*$", linha)
            if m:
                fechar()
                ident, dados = m.group(1), {}
                lidas += 1
                continue
            m = re.match(r"^    gatilhos:\s*(.*?)\s*$", linha)
            if m and ident:
                dados["gatilhos"] = m.group(1)
                continue
            m = re.match(r'^    (\w+):\s*"?(.*?)"?\s*$', linha)
            if m and ident:
                dados[m.group(1)] = m.group(2)
        fechar()
        if total is None or lidas != total:
            return None                  # ilegível, ou cortado: não confie
        return achadas
    except Exception:
        return None


def arquivos_de_licao(licoes: Path) -> list:
    """Os `docs/licoes/*.md` de um acervo, sem o `README.md` (a subpasta `arquivo/` fica de fora do glob).

    Só arquivos: uma pasta chamada `x.md` derrubava o gancho a cada ação (`PermissionError` no
    Windows), na varredura e na conferência do índice.
    """
    if not licoes.is_dir():
        return []
    return [arq for arq in sorted(licoes.glob("*.md"))
            if arq.name != "README.md" and arq.is_file()]


def do_arquivo(arq: Path) -> tuple:
    """(id, area, tipo, gatilhos) de UMA lição, lida do Markdown."""
    texto = arq.read_text(encoding="utf-8", errors="ignore")
    return (campo(texto, "id") or arq.stem, campo(texto, "area"), campo(texto, "tipo"),
            ler_gatilhos(texto))


def do_markdown(licoes: Path):
    """Varredura do acervo: usada só quando o índice não presta."""
    return [do_arquivo(arq) for arq in arquivos_de_licao(licoes)]


def fora_do_indice(acervo, pasta: Path) -> tuple:
    """(nomes, lições): as de `docs/licoes/` que o índice legível não traz, lidas do Markdown.

    Lista os nomes e só abre os arquivos que faltam. O id é o nome do arquivo, e não o `id:`, que
    a régua não conferiu nesta lição e pode ser qualquer coisa: o sinal se busca por
    `<nome>.md`, e a marca da sessão leva o nome (um `id:` com `../` sairia da pasta da marca).
    """
    ids = {ident for ident, _a, _t, _g in acervo}
    nomes, licoes = [], []
    for arq in arquivos_de_licao(pasta):
        if arq.stem not in ids:
            _id, area, tipo, gatilhos = do_arquivo(arq)
            nomes.append(arq.stem)
            licoes.append((arq.stem, area, tipo, gatilhos))
    return nomes, licoes


def ler_acervo(pasta: Path) -> tuple:
    """(lições, degradou, faltam) de UM acervo, o da raiz `pasta`.

    `degradou` = o índice não prestou e a lista veio do Markdown. `faltam` = os nomes das lições
    que o índice legível não traz (vazio quando ele degradou): elas entram pelo Markdown.
    """
    licoes = pasta / "docs" / "licoes"
    acervo = do_indice(pasta / ".claude" / "indice" / "licoes.yaml")
    if acervo is None:
        return do_markdown(licoes), True, []
    faltam, extras = fora_do_indice(acervo, licoes)
    return acervo + extras, False, faltam


def candidatas(areas, alvos, geral=None):
    """Devolve (lições, estados): as lições como (id, área, tipo, pasta das lições), na ordem de
    entrega, e um estado por acervo lido, (geral?, degradou, faltam), o do projeto primeiro.

    `alvos` = o caminho e o comando da ação, os textos contra os quais os gatilhos são testados.
    Lição com gatilho que presta só entra se um deles casar, e entra na frente; lição sem gatilho
    (ou só com gatilho inválido) entra pela área. `geral` = a pasta do central (`acervo_geral`):
    as dele vêm depois das do projeto em cada grupo, e o id que está no projeto não entra dele.
    """
    acervos = [(False, RAIZ)] + ([(True, geral)] if geral is not None else [])
    por_gatilho, por_area, estados, do_projeto = [], [], [], set()
    for e_geral, pasta in acervos:
        acervo, degradou, faltam = ler_acervo(pasta)
        estados.append((e_geral, degradou, faltam))
        licoes = pasta / "docs" / "licoes"
        for ident, area, tipo, gatilhos in acervo:
            if e_geral and ident in do_projeto:
                continue                  # a do projeto vence a geral de mesmo id
            expressoes = compilar(gatilhos)
            if expressoes:
                if any(rx.search(alvo) for rx in expressoes for alvo in alvos):
                    por_gatilho.append((ident, area, tipo, licoes))
            elif area in areas:
                por_area.append((ident, area, tipo, licoes))
        if not e_geral:
            do_projeto = {ident for ident, _a, _t, _g in acervo}
    return por_gatilho + por_area, estados


def tipo_da_regra(bloco: str):
    """O valor da linha `tipo:` logo abaixo da primeira `areas:` de um bloco `## Regra N`; None sem
    ela. Um `tipo:` em outro lugar é texto da regra. A régua lê por aqui também."""
    m = re.search(r"^areas:.*(?:\ntipo:(.*))?", bloco, re.M)
    return m.group(1).strip() if m and m.group(1) is not None else None


def regras_para(areas):
    """As regras de área que valem para estas áreas, com o texto INTEIRO: (número, título, corpo,
    tipo). [] sem o arquivo.

    Formato de `docs/regras-de-area.md`: um bloco por regra, `## Regra N — Título` (travessão,
    U+2014), a linha `areas: a, b` logo abaixo, e o corpo até o próximo `## Regra` ou um `---`.
    Regra de área serve para o que só muda a decisão de quem mexe naquela área; o que vale para
    toda tarefa fica no AGENTS.md.
    """
    try:
        texto = REGRAS_DE_AREA.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return []
    fora = []
    for bloco in re.split(r"\n(?=## Regra )", texto):
        m = re.match(r"## Regra (\d+)\s+—\s+(.+)", bloco)
        if not m:
            continue
        ma = re.search(r"^areas:\s*(.+)$", bloco, re.M)
        if not ma:
            continue
        das = {a.strip() for a in ma.group(1).split(",") if a.strip()}
        if not (das & areas):
            continue
        corpo = bloco[ma.end():].strip()
        corpo = re.split(r"\n---\s*$", corpo, maxsplit=1, flags=re.M)[0].strip()
        fora.append((int(m.group(1)), m.group(2).strip(), corpo, tipo_da_regra(bloco)))
    return fora


def sinal_de(ident: str, licoes: Path) -> str:
    """Abre o Markdown de UMA lição, no acervo dela: a evidência mora lá, não no índice."""
    arq = licoes / f"{ident}.md"
    if not arq.is_file():
        return ""
    return como_perceber(arq.read_text(encoding="utf-8", errors="ignore"))


# ------------------------------------------------------------------ a marca da sessão

# O nome da marca do aviso "índice defasado": sem `:`, como a `regra-N`.
MARCA_DEFASADO = "aviso-indice-defasado"
MARCA_DEFASADO_GERAL = "aviso-indice-defasado-geral"


def pasta_de_marca(dados: dict):
    """A pasta onde cada lição entregue NESTA sessão, a ESTE agente, vira um arquivo vazio.

    **Um arquivo por lição, criado com `O_CREAT | O_EXCL`.** O Claude Code dispara ferramentas
    em paralelo; com um arquivo único (ler, decidir, acrescentar), duas invocações simultâneas
    liam a mesma marca e entregavam as mesmas lições. A criação exclusiva é atômica: só uma
    invocação vence, e só ela entrega.

    **Uma marca por agente.** Um subagente recebe o mesmo `session_id` e o mesmo
    `scratchpad_dir` da conversa que o criou; o que muda é o `agent_id` (ausente na conversa
    principal). Com a marca por sessão, o subagente, que começa com o contexto zerado, herdaria
    a marca e não receberia lição nenhuma que a principal já tivesse recebido.

    Preferência pelo `scratchpad_dir` do stdin (é por sessão e o harness o limpa). Sem ele, cai
    no `session_id` sob o temp do sistema, com limpeza das marcas de mais de 7 dias. Sem os dois,
    ou se a pasta não puder ser criada, devolve None e o gancho injeta sem deduplicar.

    Limite conhecido: depois de uma compactação de contexto, nada no stdin avisa que o agente
    esqueceu; as lições já marcadas não voltam.
    """
    agente = str(dados.get("agent_id") or "principal")
    if not re.fullmatch(r"[\w-]{1,128}", agente):
        agente = "principal"
    scratch = dados.get("scratchpad_dir")
    if scratch:
        try:
            p = Path(scratch) / "licoes-entregues" / agente
            p.mkdir(parents=True, exist_ok=True)
            return p
        except Exception:
            pass
    sessao = dados.get("session_id")
    if sessao and re.fullmatch(r"[\w-]{1,128}", str(sessao)):
        try:
            temp = Path(tempfile.gettempdir())
            limite = time.time() - 7 * 86400
            for velha in temp.glob("claude-licoes-*"):
                try:
                    if velha.stat().st_mtime < limite and velha.is_dir():
                        shutil.rmtree(velha, ignore_errors=True)
                except Exception:
                    pass
            p = temp / f"claude-licoes-{sessao}" / agente
            p.mkdir(parents=True, exist_ok=True)
            return p
        except Exception:
            pass
    return None


def ja_entregues(pasta) -> set:
    """Pré-filtro barato: os ids que já têm arquivo. A palavra final é de `reivindicar`."""
    if pasta is None:
        return set()
    try:
        return {p.name for p in pasta.iterdir()}
    except Exception:
        return set()                     # marca ilegível: trata como vazia, e injeta


def reivindicar(pasta, ident: str) -> bool:
    """True = esta invocação é a dona da entrega. Atômico: só uma invocação vence.

    Qualquer falha que não seja "outra invocação já pegou" devolve True: degrada para injetar,
    nunca para silenciar.
    """
    if pasta is None:
        return True
    try:
        fd = os.open(str(pasta / ident), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
        return True
    except FileExistsError:
        return False
    except Exception:
        return True


def devolver(pasta, ids) -> None:
    """Desfaz reivindicações de lições que não chegaram a ser entregues."""
    if pasta is None:
        return
    for ident in ids:
        try:
            (pasta / ident).unlink()
        except Exception:
            pass


def sem_texto(comando: str) -> str:
    """O comando sem o texto que ele carrega: corpo de heredoc e trechos entre aspas.

    A área sai do que o comando FAZ. Uma mensagem de commit ou um padrão de grep que cita
    "docker" não é operação de deploy.
    """
    comando = re.sub(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?^\s*\2\s*$", r"\3", comando,
                     flags=re.S | re.M)
    # O que vai dentro de `bash -c "..."` ou `pwsh -Command '...'` é o próprio comando: fica.
    comando = re.sub(r"(-c|-Command)\s+(['\"])(.*?)\2", r"\1 \3", comando, flags=re.S)
    return re.sub(r"'[^']*'|\"[^\"]*\"", "", comando)


_CABECALHO_DO_PATCH = re.compile(
    r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+?)\s*$", re.M)


def caminhos_do_patch(patch: str) -> list:
    """Os caminhos que um patch do Codex (`apply_patch`) toca, com `/`, na ordem em que aparecem.

    Lê só as linhas de cabeçalho (`*** Add File: `, `*** Update File: `, `*** Delete File: ` e
    `*** Move to: `); o resto do patch é conteúdo.
    """
    vistos = []
    for c in _CABECALHO_DO_PATCH.findall(patch):
        c = c.replace("\\", "/")
        if c not in vistos:
            vistos.append(c)
    return vistos


# ------------------------------------------------------------------ main


def main():
    try:
        dados = json.load(sys.stdin)
    except Exception as e:
        # stdin ilegível é defeito, não "nada a entregar". Sair com 3 faz o `gancho.sh` avisar o
        # agente e o usuário. Nunca 2: é o código que bloqueia a ferramenta.
        sys.stderr.write(f"stdin do gancho não é JSON: {type(e).__name__}\n")
        sys.exit(3)
    if not isinstance(dados, dict):
        return

    entrada = dados.get("tool_input") or {}
    if not isinstance(entrada, dict):
        return
    areas = set()

    if dados.get("tool_name") == "apply_patch":
        # Codex: a edição de arquivo chega como um patch em `tool_input.command`. Valem só os
        # caminhos do cabeçalho; o corpo é conteúdo, e casar gatilho contra ele entregaria a lição
        # de `pytest` a quem só escreveu a palavra num arquivo.
        caminhos = caminhos_do_patch(str(entrada.get("command") or ""))
        cru = comando = ""
    else:
        caminho = str(entrada.get("file_path") or "").replace("\\", "/")
        caminhos = [caminho] if caminho else []
        # O `code` é o Luau do `execute_luau` do Studio MCP (o extra Roblox): vale como um comando.
        cru = entrada.get("command") or entrada.get("code") or ""
        cru = " ".join(map(str, cru)) if isinstance(cru, list) else str(cru)
        comando = sem_texto(cru)

    for caminho in caminhos:
        for trecho, area in POR_CAMINHO:
            if trecho in caminho:
                areas.add(area)
        if os.path.splitext(caminho)[1][1:].lower() in EXTENSOES_DE_CODIGO:
            areas.add("codigo")

    if comando:
        for padrao, lista in POR_COMANDO:
            if re.search(padrao, comando, re.I):
                areas.update(lista)

    # Sem área, a ação ainda pode casar com o gatilho de uma lição. O gatilho vê também o comando
    # CRU: o `sem_texto` serve à área, mas apaga o que está entre aspas
    # (`ssh host 'docker compose up -d'` viraria `ssh host `).
    alvos = [t for t in (*caminhos, cru, comando) if t]
    if not alvos:
        return

    geral = acervo_geral()
    licoes, estados = candidatas(areas, alvos, geral)
    regras = regras_para(areas)
    # Os avisos "índice defasado" que esta ação pode dar: (marca, aviso), um por acervo.
    defasados = [(MARCA_DEFASADO_GERAL if e_geral else MARCA_DEFASADO,
                  aviso_defasado(faltam, geral if e_geral else None))
                 for e_geral, _degradou, faltam in estados if faltam]
    if not licoes and not regras and not defasados:
        return

    marca = pasta_de_marca(dados)
    vistas = ja_entregues(marca)
    # Nada novo para este agente (nem regra, nem lição, nem o aviso do índice defasado): sai antes
    # de carregar o golem.py, que é o custo maior da ação.
    if (all(f"regra-{r[0]}" in vistas for r in regras) and all(l[0] in vistas for l in licoes)
            and all(m in vistas for m, _a in defasados)):
        return

    # O teto antes de qualquer reivindicação: se o golem.py faltar, o script cai aqui, sem ter
    # marcado como entregue uma regra que não chegou.
    teto = teto_do_gancho()

    # As regras vêm primeiro e SEM teto: são mandato, não sinal. O nome do arquivo de marca é
    # `regra-N` (`regra:N` não é nome de arquivo válido no Windows).
    regras_novas = [r for r in regras
                    if f"regra-{r[0]}" not in vistas and reivindicar(marca, f"regra-{r[0]}")]

    # O aviso do índice defasado, uma vez por sessão e por agente e por acervo, pela marca dele.
    avisos = [(m, a) for m, a in defasados if m not in vistas and reivindicar(marca, m)]

    # Lições: o pré-filtro descarta as já vistas; a reivindicação atômica decide as disputadas.
    entregar, examinadas = [], 0
    for licao in licoes:
        if licao[0] in vistas:
            continue
        if len(entregar) >= teto:
            break
        examinadas += 1
        if reivindicar(marca, licao[0]):
            entregar.append(licao)
    restantes = sum(1 for l in licoes if l[0] not in vistas) - examinadas

    if not regras_novas and not entregar and not avisos:
        return  # tudo o que vale aqui já foi entregue nesta sessão

    reivindicadas = ([f"regra-{r[0]}" for r in regras_novas]
                     + [l[0] for l in entregar] + [m for m, _a in avisos])
    degradados = [aviso_degradou(geral if e_geral else None)
                  for e_geral, degradou, _f in estados if degradou]
    try:
        entregar_saida(areas, degradados + [a for _m, a in avisos], regras_novas, entregar,
                       restantes, geral)
    except BaseException:
        # A marca foi gravada ANTES da entrega (é o que torna a reivindicação atômica). Se a
        # montagem ou a escrita falharem, devolve as lições; senão elas ficariam marcadas e nunca
        # chegariam, o que é silêncio.
        devolver(marca, reivindicadas)
        raise


def _o_indice(geral) -> tuple:
    """O índice de que o aviso fala, e como regerá-lo."""
    if geral is None:
        return ("O índice de lições (`.claude/indice/licoes.yaml`)",
                "Rode `python3 .claude/regua.py --gerar`.")
    indice = (geral / ".claude" / "indice" / "licoes.yaml").as_posix()
    regua = (KIT / ".claude" / "regua.py").as_posix()
    return (f"O índice do acervo geral (`{indice}`)",
            f"Para regerá-lo, rode a régua do kit com a pasta corrente no central: "
            f"`cd \"{geral.as_posix()}\" && python3 \"{regua}\" --gerar`.")


def aviso_degradou(geral) -> str:
    indice, regerar = _o_indice(geral)
    return (f"⚠️ {indice} está ilegível, cortado ou ausente: entregando pela varredura do "
            f"Markdown. {regerar}")


def aviso_defasado(faltam, geral) -> str:
    indice, regerar = _o_indice(geral)
    pasta = "docs/licoes/" if geral is None else (geral / "docs" / "licoes").as_posix() + "/"
    if geral is None:
        regerar = ("Para pôr o índice em dia: o `git add` de cada uma e o `--gerar` da régua (o "
                   "passo 4 da skill `licao` traz os comandos).")
    return (f"⚠️ {indice} está defasado: {len(faltam)} lição(ões) de `{pasta}` fora dele "
            f"({', '.join(faltam)}). Elas chegam mesmo assim, lidas do Markdown. {regerar}")


def o_caso(ident: str, licoes: Path) -> tuple:
    """O que vai em volta do tipo de uma lição: `do kit, ` antes, e o caso (o `gatilho:`) depois."""
    arq = licoes / f"{ident}.md"
    if not arq.is_file():
        return "", ""
    texto = arq.read_text(encoding="utf-8", errors="ignore")
    caso = campo(texto, "gatilho").replace('\\"', '"')
    return ("do kit, " if campo(texto, "origem") == "kit" else "",
            f"; o caso: {caso}" if caso else "")


def _itens(entregar, com_caso: bool) -> list:
    linhas = []
    for ident, _area, tipo, licoes in entregar:
        if com_caso:
            antes, depois = o_caso(ident, licoes)
            tipo = f"{antes}{tipo}{depois}"
        sinal = sinal_de(ident, licoes)
        if not sinal:
            linhas.append(f"- **{ident}** ({tipo})")
        elif "\n" in sinal:
            # Sinal de várias linhas vai como bloco indentado, senão a lista vira parágrafo.
            linhas.append(f"- **{ident}** ({tipo}):")
            linhas.extend("  " + l if l else "" for l in sinal.splitlines())
        else:
            linhas.append(f"- **{ident}** ({tipo}): {sinal}")
    return linhas


# Acima do limite, o agente corta o texto, salva o inteiro num arquivo e não manda lê-lo. No Claude
# Code são 10.000 caracteres (https://code.claude.com/docs/en/hooks, "JSON output"), contados em
# unidades UTF-16 (medido: E1 da spec 2026-12-28-correcao-texto-longo-do-gancho); no Codex, uns 2.500
# tokens (https://learn.chatgpt.com/docs/hooks, "Large hook output"), que o código dele conta como
# bytes / 4 (E6). Bytes em UTF-8 cobrem os dois: nunca são menos que as unidades UTF-16.
LIMITE_DO_AGENTE = 10_000


# O que fazer com as regras de `tipo: gosto`. Vai aqui, e não na introdução do `regras-de-area.md`,
# que não chega ao agente (lição `a-regra-de-area-chega-sem-a-introducao-do-arquivo`).
FRASE_DO_GOSTO = (
    "As de `tipo: gosto` são o estilo que o usuário aprovou: siga-as no que você escrever. Se ele "
    "pedir diferente, faça o que ele pediu e avise no fim da parte, com três saídas: corrigir, "
    "deixar assim, me explica.")

# O que fazer com o caso de cada lição. Foi medida assim, com o Claude (a spec da fase 6c).
FRASE_DO_CASO = (
    "Se uma destas lições mudar o que você faz agora, conte o caso ao usuário no fim do turno, numa "
    "linha, em palavras simples e sem o nome da lição: \"Da outra vez, <o que aconteceu>; por isso, "
    "<o que você fez diferente>.\" Da marcada `do kit`, que não foi neste projeto, comece por \"Uma "
    "lição do Golem:\".")
FRASE_DO_CASO_GERAL = " Das do acervo geral, por \"Uma lição de outro projeto:\"."


def _montar(areas, avisos, regras_novas, entregar, restantes, geral, com_caso: bool) -> str:
    linhas = []
    for aviso in avisos:
        linhas.append(aviso)
        linhas.append("")
    if regras_novas:
        linhas.append(
            f"Regras de área para {', '.join(sorted(areas))} (docs/regras-de-area.md):"
        )
        linhas.append("")
        if any(tipo == "gosto" for *_r, tipo in regras_novas):
            linhas.append(FRASE_DO_GOSTO)
            linhas.append("")
        for numero, titulo, corpo, _tipo in regras_novas:
            linhas.append(f"**Regra {numero} — {titulo}**")
            linhas.append(corpo)
            linhas.append("")

    # Ação sem área só chega aqui por gatilho: o rótulo não pode sair vazio.
    para = ", ".join(sorted(areas)) or "esta ação"
    do_projeto = [l for l in entregar if geral is None or l[3] != geral / "docs" / "licoes"]
    gerais = [l for l in entregar if l not in do_projeto]
    if do_projeto:
        linhas.append(
            f"Lições registradas para {para} "
            f"(docs/licoes/ — armadilhas registradas neste projeto):"
        )
        linhas.append("")
        linhas.extend(_itens(do_projeto, com_caso))
    if gerais:
        if do_projeto:
            linhas.append("")
        linhas.append(
            f"Lições do acervo geral para {para} "
            f"({(geral / 'docs' / 'licoes').as_posix()}/ — armadilhas que valem para todo projeto, "
            f"no Golem central):"
        )
        linhas.append("")
        linhas.extend(_itens(gerais, com_caso))
    if entregar and restantes:
        # Com ações paralelas este número é aproximado; a entrega em si é exata.
        onde = "docs/licoes/<id>.md" if geral is None else "o <id>.md na pasta de cada bloco"
        linhas.append(
            f"- (+{restantes} ainda não vistas nessa área: chegam na próxima ação que a "
            f"tocar, ou leia {onde})"
        )
    if entregar and com_caso:
        linhas.append("")
        linhas.append(FRASE_DO_CASO + (FRASE_DO_CASO_GERAL if gerais else ""))
    return "\n".join(linhas)


def entregar_saida(areas, avisos, regras_novas, entregar, restantes, geral=None) -> None:
    partes = (areas, avisos, regras_novas, entregar, restantes, geral)
    texto = _montar(*partes, com_caso=True)
    if len(texto.encode("utf-8")) > LIMITE_DO_AGENTE:
        # O caso serve à conversa, e o sinal, à ação: falta espaço, sai o caso.
        texto = _montar(*partes, com_caso=False)
    if len(texto.encode("utf-8")) > LIMITE_DO_AGENTE:
        # No topo, para caber na prévia que o agente mostra. O `saved to:` é como os dois agentes
        # apresentam o caminho do arquivo.
        texto = (f"⚠️ Este texto passa do limite do agente e chega cortado. Antes de continuar, leia "
                 f"inteiro o arquivo salvo, no caminho depois de `saved to:`. Só ele traz tudo: "
                 f"{len(regras_novas)} regra(s) de área e {len(entregar)} lição(ões), que não voltam "
                 f"nesta sessão.\n\n{texto}")

    sys.stdout.write(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": texto,
        },
        "suppressOutput": True,
    }) + "\n")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
