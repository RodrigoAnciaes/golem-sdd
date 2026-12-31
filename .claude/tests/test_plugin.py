# Golem SDD · © 2026 Rodrigo Anciães Patelli · licença MIT (.claude/LICENSE) · https://github.com/RodrigoAnciaes/golem-sdd
"""O esqueleto do plugin (fase 3, o Golem central): o próprio kit é o plugin e o marketplace.

O `.claude-plugin/plugin.json` aponta as skills, os agentes e o gancho para dentro de `.claude/`,
onde o kit também os usa para se desenvolver. O `.claude/hooks/hooks.json` é o gancho do
`.claude/settings.json` com o lançador no `${CLAUDE_PLUGIN_ROOT}`: os dois não podem divergir.
"""
import json
import re
import subprocess

from conftest import AMBIENTE, RAIZ
from test_codex import _sh
from test_credito import NOME, URL

PLUGIN = RAIZ / ".claude-plugin" / "plugin.json"
MARKETPLACE = RAIZ / ".claude-plugin" / "marketplace.json"
LANCADOR_DO_PROJETO = ('sh "${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null)}'
                       '/.claude/hooks/gancho.sh"')
LANCADOR_DO_PLUGIN = 'sh "${CLAUDE_PLUGIN_ROOT}/.claude/hooks/gancho.sh"'


def _json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


def test_o_manifesto_aponta_todas_as_skills_e_todos_os_agentes_do_kit():
    p = _json(PLUGIN)
    assert p["name"] == "golem"
    assert p["skills"] == "./.claude/skills/"
    assert (RAIZ / p["skills"]).is_dir()
    agentes = sorted(p["agents"])
    no_kit = sorted(f"./.claude/agents/{a.name}" for a in (RAIZ / ".claude" / "agents").glob("*.md"))
    assert agentes == no_kit, "o manifesto e a pasta .claude/agents/ divergem"
    assert all((RAIZ / a).is_file() for a in agentes)
    assert p["hooks"] == "./.claude/hooks/hooks.json" and (RAIZ / p["hooks"]).is_file()


def test_o_manifesto_traz_o_credito_e_nasce_desligado():
    p = _json(PLUGIN)
    assert p["author"]["name"] == NOME
    assert p["homepage"] == URL
    assert p["license"] == "MIT"
    assert p["defaultEnabled"] is False, "sem isto, o plugin liga em todo projeto do usuário"


def test_o_marketplace_lista_o_proprio_kit():
    m = _json(MARKETPLACE)
    assert m["name"] == "golem"
    assert m["owner"]["name"] == NOME
    assert [(e["name"], e["source"]) for e in m["plugins"]] == [("golem", "./")]


def test_o_gancho_do_plugin_e_o_do_settings_com_o_lancador_trocado():
    """Os mesmos `matcher`, `timeout`, `statusMessage` e a mesma queda (o `|| printf`)."""
    settings = _json(RAIZ / ".claude" / "settings.json")["hooks"]
    for grupo in settings["PreToolUse"]:
        for gancho in grupo["hooks"]:
            assert gancho["command"].startswith(LANCADOR_DO_PROJETO), gancho["command"][:80]
            gancho["command"] = LANCADOR_DO_PLUGIN + gancho["command"][len(LANCADOR_DO_PROJETO):]
    assert _json(RAIZ / ".claude" / "hooks" / "hooks.json") == {"hooks": settings}


# ------------------------------------------- as skills acham o kit pela pasta delas (G4)

SKILLS = RAIZ / ".claude" / "skills"
DO_KIT = re.compile(r"\.claude/(golem|regua|instalar_codex)\.py|\.claude/hooks/")
# A única menção sem o prefixo: o texto literal do aviso do gancho, citado pela `diagnostico`.
CITACOES = ('"não achei .claude/hooks/licoes_relevantes.py"',)


def _arquivos_md():
    return sorted(list(SKILLS.rglob("*.md")) + list((RAIZ / ".claude" / "agents").glob("*.md")))


def test_nenhuma_skill_nem_agente_chama_um_arquivo_do_kit_pelo_caminho_do_projeto():
    """No plugin, o projeto não tem `.claude/regua.py` nem `.claude/hooks/`: o caminho sai da pasta da
    skill (`${CLAUDE_SKILL_DIR}/../../regua.py`, que não cita `.claude/`, ou
    `${CLAUDE_SKILL_DIR}/../../../.claude/regua.py`) ou do `$KIT` que a `iniciar-sdd` calcula dela."""
    soltas = []
    for md in _arquivos_md():
        for n, linha in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if any(c in linha for c in CITACOES):
                continue
            for m in DO_KIT.finditer(linha):
                antes = linha[:m.start()]
                if not (antes.endswith("${CLAUDE_SKILL_DIR}/../../../") or antes.endswith("$KIT/")):
                    soltas.append(f"{md.relative_to(RAIZ).as_posix()}:{n}: {linha.strip()}")
    assert not soltas, "chamadas pelo caminho do projeto:\n" + "\n".join(soltas)


# As etapas do WORKFLOW.md que cada skill relê (o R4 da fase 5).
ETAPAS = {"iniciar-sdd": [0], "constituicao": [1], "spec-de-fase": [2], "implementar-fase": [3, 4, 5],
          "validar-fase": [5], "replanejar-roadmap": [6]}


def _secao(n: int) -> list:
    """As linhas da seção `## n.` do WORKFLOW.md, como o `awk` das skills as lê."""
    linhas, dentro = [], False
    for linha in (RAIZ / "WORKFLOW.md").read_text(encoding="utf-8").splitlines():
        if linha.startswith("## "):
            dentro = linha.startswith(f"## {n}.")
        if dentro:
            linhas.append(linha)
    return linhas


def test_cada_etapa_do_workflow_abre_com_a_linha_dela():
    """O texto por extenso é o do R4 da spec da fase 5: a linha chega ao usuário como está aqui."""
    linhas = {}
    for n in range(7):
        secao = _secao(n)
        assert secao, f"o WORKFLOW.md não tem a seção {n}"
        linhas[n] = [l for l in secao if l.startswith("> Etapa ")]
        assert len(linhas[n]) == 1 and secao[2] == linhas[n][0], f"etapa {n}: {linhas[n]}"
        titulo = re.sub(r"^## \d\. | \(.*\)$", "", secao[0]).lower()
        assert re.fullmatch(rf"> Etapa {n} de 6: {titulo}\. Por quê: .+\. Depois: .+\.",
                            linhas[n][0]), linhas[n][0]
    assert not _secao(7), "etapa nova: o \"de 6\" mudou"
    assert linhas == {
        0: ["> Etapa 0 de 6: "
            "preparar o projeto. Por quê: o Golem precisa das regras, das pastas e do "
            "registro para trabalhar nele. Depois: constituição (etapa 1)."],
        1: ["> Etapa 1 de 6: "
            "constituição. Por quê: o que o projeto é, para quem e com que ferramentas é o "
            "que toda spec vai citar. Depois: spec da fase (etapa 2)."],
        2: ["> Etapa 2 de 6: "
            "spec da fase. Por quê: o que não está escrito some na próxima conversa. Depois: "
            "implementar por grupos (etapa 3), só com o seu ok."],
        3: ["> Etapa 3 de 6: "
            "implementar por grupos. Por quê: um pedaço pequeno por vez é mais fácil de "
            "conferir e de desfazer. Depois: revisar e validar (etapa 4)."],
        4: ["> Etapa 4 de 6: "
            "revisar e validar. Por quê: quem não escreveu acha o que o autor não vê. Depois:"
            " validar a fase (etapa 5)."],
        5: ["> Etapa 5 de 6: "
            "validar a fase. Por quê: só rodar cada critério mostra se está pronto. Depois: a"
            " próxima fase (etapa 2) ou replanejar (etapa 6)."],
        6: ["> Etapa 6 de 6: "
            "replanejar. Por quê: o que se aprendeu muda o que falta fazer. Depois: a próxima"
            " fase (etapa 2)."],
    }


def test_cada_skill_de_etapa_rele_a_secao_dela():
    for skill, numeros in ETAPAS.items():
        texto = (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")
        comandos = re.findall(r"^awk '/\^## (\d)\\\./\{d=1; print; next\} /\^## /\{d=0\} d' "
                              r'"\$\{CLAUDE_SKILL_DIR\}/\.\./\.\./\.\./WORKFLOW\.md"$', texto, re.M)
        assert comandos == [str(numeros[0])], f"{skill}: {comandos}"
        assert f"`> Etapa {numeros[0]} de 6`" in texto, skill
        corrido = " ".join(texto.split())
        assert "começo do texto da primeira pergunta com botões" in corrido, skill
        assert "na primeira linha de toda mensagem que termina o turno" in corrido, skill
        for n in numeros[1:]:
            assert f"- **etapa {n}:**" in texto, f"{skill}: falta reler a etapa {n}"


def test_o_indice_da_iniciar_conversa_lista_os_documentos_sem_as_licoes(tmp_path):
    texto = (SKILLS / "iniciar-conversa" / "SKILL.md").read_text(encoding="utf-8")
    comandos = re.findall(r"^grep -r.* docs(?= +#)", texto, re.M)
    assert len(comandos) == 2, comandos
    for caminho, conteudo in {
        "docs/regras/entrega em atraso.md": "# Devolução por atraso\n\n# Outro título\n",
        "docs/sem-titulo.md": "Só o texto.\n",
        "docs/licoes/com-titulo.md": "# Uma lição\n",
        "docs/licoes/sem-titulo.md": "Outra lição.\n",
    }.items():
        arquivo = tmp_path / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(conteudo, encoding="utf-8", newline="\n")
    saidas = [subprocess.run([_sh(), "-c", c], cwd=tmp_path, env=AMBIENTE, capture_output=True,
                             encoding="utf-8").stdout.splitlines() for c in comandos]
    assert saidas == [["docs/regras/entrega em atraso.md:# Devolução por atraso"],
                      ["docs/sem-titulo.md"]]


def test_todo_caminho_pela_pasta_da_skill_existe_no_kit():
    faltam = []
    for md in sorted(SKILLS.glob("*/SKILL.md")):
        for m in re.finditer(r"\$\{CLAUDE_SKILL_DIR\}((?:/\.\.)+)/([\w./-]*\w)", md.read_text(encoding="utf-8")):
            subidas, resto = m.group(1).count(".."), m.group(2)
            if subidas not in (2, 3):
                faltam.append(f"{md.parent.name}: sobe {subidas} pastas ({m.group(0)})")
                continue
            alvo = (md.parent / m.group(1).lstrip("/") / resto).resolve()
            if not alvo.exists():
                faltam.append(f"{md.parent.name}: {m.group(0)} -> {alvo}")
    assert not faltam, "\n".join(faltam)
