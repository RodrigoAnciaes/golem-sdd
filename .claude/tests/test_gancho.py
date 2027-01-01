# Golem SDD · © 2026 Rodrigo Anciães Patelli · licença MIT (.claude/LICENSE) · https://github.com/RodrigoAnciaes/golem-sdd
"""O gancho das lições: entrega a lição que casa, cala a que não casa, e nunca cai."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import AMBIENTE, GANCHO, RAIZ as RAIZ_DO_KIT, contexto_de, escrever_licao, invocar_gancho


def ids_de(texto: str) -> list:
    return re.findall(r"^\s*-\s+\*\*([a-z0-9][a-z0-9-]+)\*\*", texto, re.M)


# --------------------------------------------------------------- o essencial: casa ou não casa


def test_injeta_a_licao_cujo_gatilho_casa(acervo, sessao):
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    texto = acervo.invocar({"command": "PYTEST -q tests"}, sessao)  # sem diferenciar maiúsculas
    assert ids_de(texto) == ["so-no-pytest"]
    assert "sinal de so-no-pytest" in texto, "a lição saiu sem o sinal 'como perceber'"


def test_nao_injeta_a_licao_cujo_gatilho_nao_casa(acervo, sessao):
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.licao("so-no-push", gatilhos=[r"'\bgit\s+push\b'"])
    acervo.gerar()
    assert ids_de(acervo.invocar({"command": "git push origin x"}, sessao)) == ["so-no-push"]
    assert acervo.invocar({"command": "ls -la"}, sessao) == ""


def test_gatilho_casa_com_o_caminho_do_arquivo(acervo, sessao):
    """O caminho chega com `\\` no Windows; o gancho o troca por `/` antes de testar."""
    acervo.licao("do-plano", gatilhos=[r"'specs/[^/]+/plan\.md$'"])
    acervo.gerar()
    texto = acervo.invocar({"file_path": "C:\\repo\\specs\\fase-1\\plan.md"}, sessao)
    assert ids_de(texto) == ["do-plano"]
    assert "Lições registradas para" in texto


def test_licao_com_gatilho_nao_entra_so_pela_area(acervo, sessao):
    """`specs/` acende `processo`, mas o gatilho não casa: só a lição sem gatilho sai."""
    acervo.licao("so-no-pytest", "processo", [r"'\bpytest\b'"])
    acervo.licao("toda-a-area", "processo")
    acervo.gerar()
    assert ids_de(acervo.invocar({"file_path": "specs/x/plan.md"}, sessao)) == ["toda-a-area"]


def test_gatilho_vale_fora_da_propria_area(acervo, sessao):
    acervo.licao("de-deploy-no-pytest", "deploy", [r"'\bpytest\b'"])
    acervo.gerar()
    assert ids_de(acervo.invocar({"command": "pytest -q"}, sessao)) == ["de-deploy-no-pytest"]


def test_a_que_casou_por_gatilho_vem_antes_das_da_area(acervo, sessao):
    for n in range(5):
        acervo.licao(f"a-da-area-{n}", "processo")
    acervo.licao("z-do-push", "processo", [r"'\bgit\s+push\b'"])
    (acervo.raiz / "golem.toml").write_text("gancho_teto = 4\n", encoding="utf-8")
    acervo.gerar()
    primeira = ids_de(acervo.invocar({"command": "git push origin x"}, sessao))
    assert primeira[0] == "z-do-push" and len(primeira) == 4, primeira


def test_gatilho_ve_o_texto_entre_aspas_e_a_area_nao(acervo, tmp_path):
    acervo.licao("do-compose-up", "deploy", [r"'docker\s+compose\s+up'"])
    acervo.licao("toda-a-area-deploy", "deploy")
    acervo.gerar()
    for i, (comando, esperado) in enumerate([
        # O gatilho vê o comando cru; a área (deploy, pelo `ssh`) também acende.
        ("ssh host 'docker compose up -d'", ["do-compose-up", "toda-a-area-deploy"]),
        # Mensagem de commit que cita docker não é operação de deploy.
        ('git commit -m "docker compose up quebrou"', ["do-compose-up"]),
        ("cat <<'EOF' > nota.md\ndocker no texto\nEOF", []),
    ]):
        scratch = tmp_path / f"s{i}"
        scratch.mkdir()
        assert ids_de(acervo.invocar({"command": comando}, scratch)) == esperado, comando


# --------------------------------------------------------------- uma vez por sessão, por agente


def test_segunda_acao_nao_repete_e_a_area_esgota(acervo, sessao):
    """O teto (aqui, 4) vale sobre o que é NOVO: a área inteira chega, sem repetir."""
    (acervo.raiz / "golem.toml").write_text("gancho_teto = 4\n", encoding="utf-8")
    ids = [f"processo-{n:02d}" for n in range(10)]
    for ident in ids:
        acervo.licao(ident, "processo")
    acervo.gerar()
    vistas, rodadas = [], []
    while len(rodadas) < 10:
        got = ids_de(acervo.invocar({"file_path": "specs/x.md"}, sessao))
        if not got:
            break
        rodadas.append(len(got))
        vistas += got
    assert len(vistas) == len(set(vistas)), "alguma lição saiu duas vezes"
    assert sorted(vistas) == ids
    assert rodadas == [4, 4, 2], rodadas


def test_subagente_recebe_o_que_a_principal_ja_recebeu(acervo, sessao):
    acervo.licao("do-deploy", "deploy")
    acervo.gerar()
    entrada = {"file_path": "deploy/x.sh"}
    assert ids_de(acervo.invocar(entrada, sessao)) == ["do-deploy"]
    assert ids_de(acervo.invocar(entrada, sessao)) == []
    assert ids_de(acervo.invocar(entrada, sessao, agent_id="sub-1")) == ["do-deploy"]


def test_acoes_paralelas_nao_reentregam(acervo, sessao):
    from concurrent.futures import ThreadPoolExecutor
    ids = [f"processo-{n:02d}" for n in range(12)]
    for ident in ids:
        acervo.licao(ident, "processo")
    acervo.gerar()
    with ThreadPoolExecutor(6) as ex:
        saidas = list(ex.map(
            lambda _: ids_de(acervo.invocar({"file_path": "specs/x.md"}, sessao)), range(6)))
    todas = [i for s in saidas for i in s]
    assert len(todas) == len(set(todas)), f"reentrega em paralelo: {sorted(todas)}"
    assert sorted(todas) == ids


# --------------------------------------------------------------- não cai


@pytest.mark.parametrize("payload", ["{}", "[]", '"texto"', "null", '{"tool_input": null}',
                                     '{"tool_input": {}}', '{"tool_input": "x"}',
                                     '{"tool_input": {"command": ""}}'])
def test_entrada_vazia_ou_estranha_nao_cai_e_nao_injeta(payload):
    r = invocar_gancho(GANCHO, payload)
    assert r.returncode == 0, f"{payload!r}: código {r.returncode}, {r.stderr[:300]}"
    assert r.stdout.strip() == "", f"{payload!r} injetou lixo: {r.stdout[:200]}"


@pytest.mark.parametrize("payload", ["", "nao e json"])
def test_stdin_ilegivel_sai_com_codigo_controlado(payload):
    """stdin que não é JSON é defeito: sai 3, sem traceback, e o `gancho.sh` vira isso em aviso.
    Nunca 2, que bloquearia a ferramenta."""
    r = invocar_gancho(GANCHO, payload)
    assert r.returncode == 3, f"{payload!r}: código {r.returncode}"
    assert "não é JSON" in r.stderr and "Traceback" not in r.stderr


def test_licao_malformada_nao_derruba_o_gancho(acervo, sessao):
    """Sem frontmatter, regex inválida, id trocado, bytes inválidos: o gancho segue entregando a
    lição boa. Quem acusa as ruins é a régua."""
    acervo.licao("boa", gatilhos=[r"'\bpytest\b'"])
    acervo.licao("regex-quebrada", gatilhos=["'(sem-fechar'", r"'\bpytest\b'"])
    acervo.licao("id-trocado", arquivo="outro-nome")
    pasta = acervo.raiz / "docs" / "licoes"
    (pasta / "sem-frontmatter.md").write_text("só texto, nada de ---\n", encoding="utf-8")
    (pasta / "binario.md").write_bytes(b"---\nid: \xff\xfe\x00\n---\n\x00\x01")
    (pasta / "aspas-abertas.md").write_text(
        "---\nid: aspas-abertas\narea: processo\ntipo: armadilha\ngatilhos:\n  - 'sem-fechar\n---\n",
        encoding="utf-8")
    # Pelo índice (gerado sem as validações) e pelo Markdown (índice ausente).
    acervo.gerar()
    assert "boa" in ids_de(acervo.invocar({"command": "pytest -q"}, sessao))
    acervo.indice.unlink()
    outra = sessao.parent / "outra"
    outra.mkdir()
    texto = acervo.invocar({"command": "pytest -q"}, outra)
    assert "boa" in ids_de(texto)
    assert "ilegível, cortado ou ausente" in texto


def test_indice_corrompido_degrada_para_o_markdown(acervo, sessao):
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.indice.write_text("isto nao e o indice\n:::\n", encoding="utf-8")
    texto = acervo.invocar({"command": "pytest -q"}, sessao)
    assert "ilegível, cortado ou ausente" in texto
    assert ids_de(texto) == ["so-no-pytest"]


def test_indice_cortado_degrada_para_o_markdown(acervo, sessao):
    """O índice declara `total: N`; se as entradas lidas não baterem, ele está pela metade."""
    acervo.licao("a-primeira", gatilhos=[r"'\bpytest\b'"])
    acervo.licao("b-segunda", gatilhos=[r"'\bpytest\b'"])
    texto = acervo.gerar()
    cortado = texto.split("  b-segunda:")[0] + "total: 2\n"
    acervo.indice.write_text(cortado, encoding="utf-8")
    saida = acervo.invocar({"command": "pytest -q"}, sessao)
    assert "ilegível, cortado ou ausente" in saida
    assert ids_de(saida) == ["a-primeira", "b-segunda"]


def test_marca_corrompida_ainda_entrega(acervo, sessao):
    acervo.licao("do-deploy", "deploy")
    acervo.gerar()
    (sessao / "licoes-entregues").write_bytes(b"\x00 lixo no lugar da pasta \x00")
    import uuid
    payload = {"session_id": "t-" + uuid.uuid4().hex[:10], "scratchpad_dir": str(sessao),
               "tool_input": {"file_path": "deploy/x.sh"}}
    assert ids_de(contexto_de(invocar_gancho(acervo.script, payload))) == ["do-deploy"]


def test_ids_hostis_nao_escapam_da_pasta_e_ainda_entregam(acervo, sessao):
    acervo.licao("do-deploy", "deploy")
    acervo.gerar()
    payload = {"session_id": "../../fora", "agent_id": "../../fora", "scratchpad_dir": str(sessao),
               "tool_input": {"file_path": "deploy/x.sh"}}
    assert ids_de(contexto_de(invocar_gancho(acervo.script, payload))) == ["do-deploy"]
    assert not (sessao.parent / "fora").exists()


def test_licoes_voltam_quando_a_entrega_falha(acervo, sessao, monkeypatch):
    """A marca é gravada ANTES da entrega; se a montagem falhar, ela é desfeita."""
    import io
    acervo.licao("do-deploy", "deploy")
    acervo.gerar()
    gancho = acervo.regua().carregar_gancho()

    def explode(*_a):
        raise FileNotFoundError("a lição sumiu entre o is_file e a leitura")

    monkeypatch.setattr(gancho, "sinal_de", explode)
    payload = json.dumps({"session_id": "s", "scratchpad_dir": str(sessao),
                          "tool_input": {"file_path": "deploy/x.sh"}})
    monkeypatch.setattr(sys, "stdin", io.StringIO(payload))
    with pytest.raises(FileNotFoundError):
        gancho.main()
    pasta = sessao / "licoes-entregues" / "principal"
    sobras = sorted(p.name for p in pasta.iterdir()) if pasta.is_dir() else []
    assert sobras == [], f"lições ficaram marcadas sem ter sido entregues: {sobras}"


# ------------------------------------------- a lição que falta no índice (fase 4, A1)

DEFASADO = "está defasado"


def test_licao_fora_do_indice_chega_com_o_aviso_uma_vez(acervo, sessao):
    acervo.licao("a-antiga", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    acervo.licao("b-nova", gatilhos=[r"'\bcomando-novo\b'"])  # escrita sem regerar
    texto = acervo.invocar({"command": "comando-novo --x"}, sessao)
    assert ids_de(texto) == ["b-nova"] and "sinal de b-nova" in texto
    assert DEFASADO in texto and "(b-nova)" in texto, texto
    assert "ilegível, cortado ou ausente" not in texto
    # A segunda ação da sessão: a lição antiga chega, sem o aviso de novo.
    texto = acervo.invocar({"command": "pytest -q"}, sessao)
    assert ids_de(texto) == ["a-antiga"] and DEFASADO not in texto


def test_aviso_do_indice_defasado_sai_sem_licao_para_a_acao(acervo, sessao):
    acervo.licao("a-antiga", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    acervo.licao("b-nova", gatilhos=[r"'\bcomando-novo\b'"])
    texto = acervo.invocar({"command": "ls"}, sessao)
    assert ids_de(texto) == [] and DEFASADO in texto and "b-nova" in texto
    assert acervo.invocar({"command": "ls"}, sessao) == ""
    # Outro agente da mesma sessão recebe o aviso dele.
    assert DEFASADO in acervo.invocar({"command": "ls"}, sessao, agent_id="sub1")


def test_indice_em_dia_nao_avisa(acervo, sessao):
    acervo.licao("a-antiga", gatilhos=[r"'\bpytest\b'"])
    acervo.licao("b-nova", gatilhos=[r"'\bcomando-novo\b'"])
    acervo.gerar()
    assert acervo.invocar({"command": "ls"}, sessao) == ""
    texto = acervo.invocar({"command": "comando-novo"}, sessao)
    assert ids_de(texto) == ["b-nova"] and DEFASADO not in texto


def test_indice_cortado_nao_traz_o_aviso_novo(acervo, sessao):
    acervo.licao("a-primeira", gatilhos=[r"'\bpytest\b'"])
    acervo.licao("b-segunda", gatilhos=[r"'\bpytest\b'"])
    texto = acervo.gerar()
    acervo.indice.write_text(texto.split("  b-segunda:")[0] + "total: 2\n", encoding="utf-8")
    saida = acervo.invocar({"command": "pytest -q"}, sessao)
    assert "ilegível, cortado ou ausente" in saida and DEFASADO not in saida


def test_o_aviso_volta_a_marca_quando_a_entrega_falha(acervo, sessao, monkeypatch):
    import io
    acervo.gerar()
    acervo.licao("b-nova", gatilhos=[r"'\bcomando-novo\b'"])
    gancho = acervo.regua().carregar_gancho()

    def explode(*_a, **_k):
        raise OSError("o stdout fechou")

    monkeypatch.setattr(gancho, "entregar_saida", explode)
    payload = json.dumps({"session_id": "s", "scratchpad_dir": str(sessao),
                          "tool_input": {"command": "ls"}})
    monkeypatch.setattr(sys, "stdin", io.StringIO(payload))
    with pytest.raises(OSError):
        gancho.main()
    pasta = sessao / "licoes-entregues" / "principal"
    sobras = sorted(p.name for p in pasta.iterdir()) if pasta.is_dir() else []
    assert sobras == [], f"o aviso ficou marcado sem ter saído: {sobras}"


def test_licao_fora_do_indice_com_frontmatter_invalido_nao_derruba(acervo, sessao):
    acervo.licao("a-antiga", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    (acervo.raiz / "docs" / "licoes" / "binaria.md").write_bytes(b"---\nid: \xff\xfe\x00\n---\n\x00")
    texto = acervo.invocar({"command": "pytest -q"}, sessao)
    assert ids_de(texto) == ["a-antiga"] and DEFASADO in texto and "binaria" in texto


def test_pasta_com_nome_de_licao_nao_derruba(acervo, sessao):
    """Uma pasta `x.md` em docs/licoes/ não é lição: nem o índice legível nem a varredura caem."""
    acervo.licao("a-antiga", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    (acervo.raiz / "docs" / "licoes" / "pasta.md").mkdir()
    assert acervo.invocar({"command": "ls"}, sessao) == ""
    acervo.indice.unlink()
    outra = sessao.parent / "outra"
    outra.mkdir()
    assert ids_de(acervo.invocar({"command": "pytest -q"}, outra)) == ["a-antiga"]


def test_licao_fora_do_indice_vale_pelo_nome_do_arquivo(acervo, sessao):
    """O `id:` que a régua não conferiu não decide o sinal nem a marca: vale o nome do arquivo."""
    acervo.gerar()
    acervo.licao("../../fora", gatilhos=[r"'\bcomando-novo\b'"], arquivo="nome-certo")
    texto = acervo.invocar({"command": "comando-novo"}, sessao)
    assert ids_de(texto) == ["nome-certo"] and "sinal de ../../fora" in texto, texto
    assert not (sessao / "fora").exists() and not (sessao.parent / "fora").exists()
    assert (sessao / "licoes-entregues" / "principal" / "nome-certo").is_file()


# --------------------------------------------------------------- regras de área (opcional)


def test_regra_de_area_chega_uma_vez_e_so_a_quem_toca_a_area(acervo, tmp_path):
    (acervo.raiz / "docs" / "regras-de-area.md").write_text(
        "# Regras de área\n\n## Regra 1 — Nada de segredo no compose\nareas: deploy\n\n"
        "Credencial vem do cofre, nunca do arquivo.\n\n---\n\n"
        "## Regra 2 - Hífen comum não é lido\nareas: deploy\n\nx\n", encoding="utf-8")
    acervo.gerar()
    s1, s2 = tmp_path / "s1", tmp_path / "s2"
    s1.mkdir()
    s2.mkdir()
    texto = acervo.invocar({"file_path": "deploy/compose.yaml"}, s1)
    assert "**Regra 1 — Nada de segredo no compose**" in texto
    assert "Credencial vem do cofre" in texto and "Regra 2" not in texto
    assert acervo.invocar({"file_path": "deploy/compose.yaml"}, s1) == ""
    assert acervo.invocar({"file_path": "specs/x.md"}, s2) == ""


def test_sem_arquivo_de_regras_nada_muda(acervo, sessao):
    acervo.gerar()
    assert acervo.invocar({"file_path": "deploy/x.sh"}, sessao) == ""


# --------------------------------------------------------------- o estilo aprovado (`tipo: gosto`)

GOSTO = "As de `tipo: gosto` são o estilo que o usuário aprovou"


def _regra(n: int, corpo: str = "Assim: `faz_soma()`.", tipo: str = "tipo: gosto\n",
           area: str = "codigo") -> str:
    return f"## Regra {n} — Título {n}\nareas: {area}\n{tipo}\n{corpo}\n"


@pytest.mark.parametrize("entrada", [
    {"file_path": "C:\\repo\\app\\main.py"},
    {"file_path": "/repo/cmd/server/Main.GO"},
    {"tool_name": "apply_patch",
     "tool_input": {"command": "*** Begin Patch\n*** Add File: web/Pagina.TSX\n+x\n*** End Patch"}},
])
def test_o_codigo_fora_de_src_recebe_a_regra(acervo, sessao, entrada):
    (acervo.raiz / "docs" / "regras-de-area.md").write_text(_regra(1), encoding="utf-8")
    acervo.gerar()
    payload = entrada if "tool_input" in entrada else {"tool_input": entrada}
    assert "**Regra 1 — Título 1**" in contexto_de(invocar_gancho(acervo.script, payload, sessao))


@pytest.mark.parametrize("arquivo", ["app/notas.md", "app/dados.csv", "py", "app/x.py.txt"])
def test_o_que_nao_e_codigo_nao_recebe_a_regra(acervo, sessao, arquivo):
    (acervo.raiz / "docs" / "regras-de-area.md").write_text(_regra(1), encoding="utf-8")
    acervo.gerar()
    assert acervo.invocar({"file_path": arquivo}, sessao) == ""


def test_a_frase_do_gosto_sai_uma_vez_e_antes_das_regras(acervo, sessao):
    (acervo.raiz / "docs" / "regras-de-area.md").write_text(
        "\n".join([_regra(1, tipo=""), _regra(2), _regra(3)]), encoding="utf-8")
    acervo.gerar()
    texto = acervo.invocar({"file_path": "app/main.py"}, sessao)
    assert texto.count(GOSTO) == 1 and texto.index(GOSTO) < texto.index("**Regra 1")
    assert texto.count("\ntipo: gosto\n") == 2, "a marca tem de chegar em cada regra de gosto"


def test_sem_regra_de_gosto_na_entrega_a_frase_nao_sai(acervo, sessao):
    """A de gosto é de outra área; e o `tipo:` no meio do texto de uma regra não é a marca."""
    (acervo.raiz / "docs" / "regras-de-area.md").write_text(
        "\n".join([_regra(1, "Escreva assim:\n\nareas: codigo\ntipo: gosto", tipo=""),
                   _regra(2, area="deploy")]),
        encoding="utf-8")
    acervo.gerar()
    texto = acervo.invocar({"file_path": "app/main.py"}, sessao)
    assert "**Regra 1" in texto and "**Regra 2" not in texto and GOSTO not in texto


# --------------------------------------------------------------- o texto acima do limite do agente

AVISO_DE_CORTE = "⚠️ Este texto passa do limite do agente e chega cortado."


def _com_regras(acervo, scratch, *corpos) -> str:
    """O texto de uma ação que recebe uma regra de área por corpo, numa sessão nova."""
    (acervo.raiz / "docs" / "regras-de-area.md").write_text(
        "\n".join(f"## Regra {n} — Título {n}\nareas: deploy\n\n{corpo}\n"
                  for n, corpo in enumerate(corpos, 1)), encoding="utf-8")
    scratch.mkdir()
    return acervo.invocar({"file_path": "deploy/x.yaml"}, scratch)


def test_o_aviso_de_corte_sai_so_acima_de_10_000_bytes(acervo, tmp_path):
    acervo.gerar()
    moldura = len(_com_regras(acervo, tmp_path / "s0", "x").encode("utf-8")) - 1
    no_limite = _com_regras(acervo, tmp_path / "s1", "x" * (10_000 - moldura))
    assert len(no_limite.encode("utf-8")) == 10_000 and AVISO_DE_CORTE not in no_limite
    acima = _com_regras(acervo, tmp_path / "s2", "x" * (10_001 - moldura))
    assert acima.startswith(AVISO_DE_CORTE)


def test_o_limite_se_conta_em_bytes_e_nao_em_caracteres(acervo, tmp_path):
    """O Codex conta bytes: o texto com acentos passa do limite antes de ter 10.000 caracteres."""
    acervo.gerar()
    texto = _com_regras(acervo, tmp_path / "s", "ã" * 6_000)
    assert texto.startswith(AVISO_DE_CORTE) and len(texto) < 10_000


def test_o_aviso_de_corte_conta_o_que_vem_e_o_resto_sai_inteiro(acervo, tmp_path):
    acervo.licao("do-deploy-a", "deploy")
    acervo.licao("do-deploy-b", "deploy")
    acervo.gerar()
    corpos = [f"Começo {n}. " + "y" * 4_000 + f" Fim {n}." for n in (1, 2, 3)]
    aviso, resto = _com_regras(acervo, tmp_path / "s", *corpos).split("\n\n", 1)
    assert aviso.startswith(AVISO_DE_CORTE) and "\n" not in aviso
    assert "`saved to:`" in aviso and "3 regra(s) de área e 2 lição(ões)" in aviso
    assert resto.startswith("Regras de área para deploy")
    partes = [*corpos, "sinal de do-deploy-a.", "sinal de do-deploy-b."]
    assert all(p in resto for p in partes)
    assert sorted(partes, key=resto.index) == partes, "a ordem mudou"


def test_uma_regra_maior_que_o_limite_sai_inteira_e_com_o_aviso(acervo, tmp_path):
    acervo.gerar()
    texto = _com_regras(acervo, tmp_path / "s", "z" * 15_000)
    assert texto.startswith(AVISO_DE_CORTE) and "1 regra(s) de área e 0 lição(ões)" in texto
    assert "z" * 15_000 in texto


# --------------------------------------------------------------- consistência e leitura


def test_areas_do_gancho_sao_validas(gancho, regua):
    """As áreas de `POR_CAMINHO` e `POR_COMANDO`, e a `codigo` da `EXTENSOES_DE_CODIGO`, têm de
    existir no vocabulário da régua."""
    usadas = ({a for _t, a in gancho.POR_CAMINHO} | {a for _p, l in gancho.POR_COMANDO for a in l}
              | {"codigo"})
    assert usadas <= set(regua.AREAS_VALIDAS), usadas - set(regua.AREAS_VALIDAS)


def test_ler_gatilhos_aspas_simples_duplas_sem_aspas_e_comentario(gancho):
    texto = ("---\nid: x\narea: processo\ngatilhos:   # opcional\n"
             "  - '\\bit''s\\b'\n"
             '  - "\\\\bpytest\\\\b"   # entre aspas duplas\n'
             "  # comentário no meio da lista\n"
             "  - \\bpush\\b  # sem aspas\n"
             "  - 'a#b'\n"
             "refs:\n  - nao-e-gatilho\n---\n\ngatilhos:\n  - nem-isto\n")
    assert gancho.ler_gatilhos(texto) == [r"\bit's\b", r"\bpytest\b", r"\bpush\b", "a#b"]
    assert gancho.ler_gatilhos("---\nid: x\narea: processo\n---\n") == []
    assert gancho.ler_gatilhos("---\ngatilhos:\n  - 'sem-fechar\n---\n") == [None]


def test_sinal_sai_inteiro(gancho):
    texto = ("---\nid: x\n---\n\n**Como perceber da próxima vez:**\n1. primeiro.\n\n"
             "2. segundo, depois da linha em branco.\n\n**Atualização de 2026-01-01.** ainda conta.\n")
    sinal = gancho.como_perceber(texto)
    assert "segundo, depois da linha em branco" in sinal and "ainda conta" in sinal
    assert "fora" not in gancho.como_perceber(texto + "\n**Outro rótulo:** fora.\n")


# --------------------------------------------------------------- as lições de exemplo do kit


def test_licoes_de_exemplo_chegam_na_acao_certa(sessao, tmp_path):
    """Com o índice e as lições que o kit traz, pelo gancho de verdade."""
    assert ids_de(contexto_de(invocar_gancho(GANCHO, {"tool_input": {"command": "pytest -q"}},
                                             sessao))) == ["suite-verde-so-vale-com-a-linha-de-resumo"]
    outra = tmp_path / "outra"
    outra.mkdir()
    assert ids_de(contexto_de(invocar_gancho(GANCHO, {"tool_input": {"command": "gh pr merge 7"}},
                                             outra))) == ["conferir-e-agir-em-chamadas-separadas"]
    terceira = tmp_path / "terceira"
    terceira.mkdir()
    assert contexto_de(invocar_gancho(GANCHO, {"tool_input": {"command": "ls -la"}}, terceira)) == ""
    # Pelo caminho: editar a configuração do pytest (onde mora o `addopts`) também traz a lição.
    quarta = tmp_path / "quarta"
    quarta.mkdir()
    assert ids_de(contexto_de(invocar_gancho(
        GANCHO, {"tool_input": {"file_path": "C:\\repo\\pyproject.toml"}}, quarta))) == [
        "suite-verde-so-vale-com-a-linha-de-resumo"]


# --------------------------------------------------------------- o lançador


def _sh():
    """O `sh` do PATH; no Windows, o do Git for Windows (`<git>/cmd/git.exe` -> `<git>/bin/sh.exe`),
    que é o que o Claude Code usa para rodar o comando do gancho."""
    sh = shutil.which("sh")
    if not sh and shutil.which("git"):
        candidato = Path(shutil.which("git")).resolve().parents[1] / "bin" / "sh.exe"
        sh = str(candidato) if candidato.is_file() else None
    if not sh:
        pytest.skip("sem `sh` no PATH nem junto do git")
    return sh


def _repassador(py: Path) -> None:
    """Um script `sh` que repassa ao Python desta suíte."""
    py.parent.mkdir(parents=True, exist_ok=True)
    executavel = Path(sys.executable).as_posix()
    py.write_text(f'#!/bin/sh\nexec "{executavel}" "$@"\n', encoding="utf-8", newline="\n")
    os.chmod(py, 0o755)


def test_lancador_entrega_e_nunca_bloqueia(acervo, sessao):
    sh = _sh()
    _repassador(acervo.raiz / ".venv" / "bin" / "python")   # o lançador acha o venv da raiz
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    lancador = acervo.raiz / ".claude" / "hooks" / "gancho.sh"
    payload = json.dumps({"session_id": "s", "scratchpad_dir": str(sessao),
                          "tool_input": {"command": "pytest -q"}})
    r = subprocess.run([sh, str(lancador)], input=payload, capture_output=True, text=True,
                       encoding="utf-8", env=AMBIENTE)
    assert r.returncode == 0, r.stderr[:300]
    assert ids_de(json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]) == ["so-no-pytest"]

    # stdin vazio: o Python sai 3, e o lançador transforma em aviso ao agente e ao usuário.
    r = subprocess.run([sh, str(lancador)], input="", capture_output=True, text=True,
                       encoding="utf-8", env=AMBIENTE)
    assert r.returncode == 0
    saida = json.loads(r.stdout)
    assert "systemMessage" in saida and "código 3" in saida["systemMessage"]
    assert "falhou" in saida["hookSpecificOutput"]["additionalContext"]
    assert (acervo.raiz / ".claude" / "gancho-falhas.log").is_file()


def test_lancador_sem_venv_usa_o_python_do_path(acervo, sessao, tmp_path):
    """Sem `.venv` na raiz nem repositório git: o lançador cai no `python3` do PATH."""
    sh = _sh()
    bin_ = tmp_path / "bin-falso"
    _repassador(bin_ / "python3")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    payload = json.dumps({"session_id": "s", "scratchpad_dir": str(sessao),
                          "tool_input": {"command": "pytest -q"}})
    ambiente = {**AMBIENTE, "PATH": str(bin_) + os.pathsep + os.environ.get("PATH", "")}
    r = subprocess.run([sh, str(acervo.raiz / ".claude" / "hooks" / "gancho.sh")], input=payload,
                       capture_output=True, text=True, encoding="utf-8", env=ambiente)
    assert r.returncode == 0, r.stderr[:300]
    saida = json.loads(r.stdout)
    assert "systemMessage" not in saida, saida.get("systemMessage")
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["so-no-pytest"]


def _quebrado(py: Path) -> None:
    """Um 'Python' que existe e não roda (o atalho da loja, o venv cujo Python sumiu)."""
    py.parent.mkdir(parents=True, exist_ok=True)
    py.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8", newline="\n")
    os.chmod(py, 0o755)


def _path_sem_python(tmp_path: Path) -> dict:
    """O PATH com `python3`, `python` e `py` quebrados na frente: só o caminho testado salva.

    Os lugares do instalador do Windows (`LOCALAPPDATA`, `PROGRAMFILES`) apontam para pastas
    vazias, senão o lançador acharia o Python real da máquina; e a pasta temporária (`TMPDIR`), onde
    ficam as marcas do aviso, é do teste. O `PROGRAMFILES` só vale pelo `_comando_do_lancador`.
    """
    bin_ = tmp_path / "bin-quebrado"
    for nome in ("python3", "python", "py"):
        _quebrado(bin_ / nome)
    vazias = tmp_path / "lugares-vazios"
    for nome in ("localappdata", "programfiles", "tmp"):
        (vazias / nome).mkdir(parents=True, exist_ok=True)
    return {**AMBIENTE, "PATH": str(bin_) + os.pathsep + os.environ.get("PATH", ""),
            "LOCALAPPDATA": str(vazias / "localappdata"),
            "PROGRAMFILES": str(vazias / "programfiles"), "TMPDIR": str(vazias / "tmp")}


def _comando_do_lancador(sh: str, lancador: Path, ambiente: dict) -> list:
    """O comando que roda o lançador com o `PROGRAMFILES` do `ambiente`, ou sem ele, se o
    `ambiente` não o tiver. No Windows, o sistema reescreve o `PROGRAMFILES` de todo processo novo,
    qualquer que seja o ambiente dado; só um `sh` o troca para o `sh` que ele chama."""
    if "PROGRAMFILES" in ambiente:
        return [sh, "-c", 'PROGRAMFILES="$2"; export PROGRAMFILES; exec sh "$1"', "sh",
                str(lancador), ambiente["PROGRAMFILES"]]
    return [sh, "-c", 'unset PROGRAMFILES; exec sh "$1"', "sh", str(lancador)]


def _rodar_lancador(sh: str, lancador: Path, sessao: Path, ambiente: dict, cwd=None) -> dict:
    payload = json.dumps({"session_id": "s", "scratchpad_dir": str(sessao),
                          "tool_input": {"command": "pytest -q"}})
    r = subprocess.run(_comando_do_lancador(sh, lancador, ambiente), input=payload,
                       capture_output=True, text=True, encoding="utf-8", env=ambiente, cwd=cwd)
    assert r.returncode == 0, r.stderr[:300]
    return json.loads(r.stdout) if r.stdout.strip() else {}


def test_lancador_pula_o_venv_que_nao_roda(acervo, sessao, tmp_path):
    """O `.venv` da raiz existe e não roda: o lançador o testa como testa o PATH, e segue."""
    sh = _sh()
    _quebrado(acervo.raiz / ".venv" / "bin" / "python")
    bin_ = tmp_path / "bin-bom"
    _repassador(bin_ / "python3")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    ambiente = {**AMBIENTE, "PATH": str(bin_) + os.pathsep + os.environ.get("PATH", "")}
    saida = _rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao, ambiente)
    assert "systemMessage" not in saida, saida.get("systemMessage")
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["so-no-pytest"]


def test_lancador_usa_py_menos_3(acervo, sessao, tmp_path):
    """Sem `.venv` e com `python3` e `python` quebrados, o `py -3` (o lançador do Windows) salva."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    py = Path(ambiente["PATH"].split(os.pathsep)[0]) / "py"
    executavel = Path(sys.executable).as_posix()
    # Só repassa se receber o `-3` primeiro: prova que o lançador chama `py -3`, não `py`.
    py.write_text(f'#!/bin/sh\n[ "$1" = "-3" ] || exit 9\nshift\nexec "{executavel}" "$@"\n',
                  encoding="utf-8", newline="\n")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    saida = _rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao, ambiente)
    assert "systemMessage" not in saida, saida.get("systemMessage")
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["so-no-pytest"]


def test_lancador_no_worktree_acha_o_venv_da_pasta_principal(acervo, sessao, tmp_path):
    """O worktree não tem `.venv` (ele é ignorado e não viaja); o da pasta principal serve.

    O PATH só tem Pythons quebrados: se a busca pela pasta principal sumir, o teste falha.
    """
    sh = _sh()
    git = shutil.which("git")
    if not git:
        pytest.skip("sem git no PATH")
    principal = acervo.raiz
    _repassador(principal / ".venv" / "bin" / "python")
    shutil.copy2(RAIZ_DO_KIT / ".gitattributes", principal / ".gitattributes")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    wt = tmp_path / "worktree-da-fase"
    identidade = ["-c", "user.name=teste", "-c", "user.email=teste@exemplo.invalid"]
    for args in (["init", "-q"], ["add", ".gitattributes", ".claude", "docs"],
                 [*identidade, "commit", "-q", "-m", "base"],
                 ["worktree", "add", "-q", str(wt)]):
        subprocess.run([git, *args], cwd=principal, check=True, capture_output=True)
    assert not (wt / ".venv").exists() and (wt / ".claude" / "hooks" / "gancho.sh").is_file()
    saida = _rodar_lancador(sh, wt / ".claude" / "hooks" / "gancho.sh", sessao,
                            _path_sem_python(tmp_path), cwd=wt)
    assert "systemMessage" not in saida, saida.get("systemMessage")
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["so-no-pytest"]


# ------------------------------------------- a linha `python` e os lugares do instalador (fase 0)


def _golem_local(pasta: Path, caminho, crlf: bool = False) -> None:
    """Um `golem.local.toml` com a linha `python`, entre aspas simples, como a skill grava."""
    fim = "\r\n" if crlf else "\n"
    texto = f"# gravado pela skill diagnostico{fim}python = '{caminho}'  # comentário{fim}"
    (pasta / "golem.local.toml").write_bytes(texto.encode("utf-8"))


def _entrega_sem_aviso(saida: dict) -> None:
    assert "systemMessage" not in saida, saida.get("systemMessage")
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["so-no-pytest"]


def test_lancador_usa_a_linha_python(acervo, sessao, tmp_path):
    """Sem `.venv` e com o PATH quebrado, só a linha `python` do golem.local.toml salva."""
    sh = _sh()
    py = tmp_path / "python-da-linha" / "python"
    _repassador(py)
    _golem_local(acervo.raiz, py)
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    _entrega_sem_aviso(_rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao,
                                       _path_sem_python(tmp_path)))


def test_lancador_prefere_a_linha_python_ao_venv(acervo, sessao, tmp_path):
    """Com um `.venv` bom e a linha `python`, a linha vence: o `.venv` nem é chamado."""
    sh = _sh()
    executavel = Path(sys.executable).as_posix()
    marcas = {nome: tmp_path / f"chamou-{nome}" for nome in ("linha", "venv")}
    for nome, py in (("linha", tmp_path / "python-da-linha" / "python"),
                     ("venv", acervo.raiz / ".venv" / "bin" / "python")):
        py.parent.mkdir(parents=True, exist_ok=True)
        py.write_text(f'#!/bin/sh\n: > "{marcas[nome].as_posix()}"\nexec "{executavel}" "$@"\n',
                      encoding="utf-8", newline="\n")
        os.chmod(py, 0o755)
        if nome == "linha":
            _golem_local(acervo.raiz, py)
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    _entrega_sem_aviso(_rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao,
                                       _path_sem_python(tmp_path)))
    assert marcas["linha"].is_file(), "o Python da linha python não foi chamado"
    assert not marcas["venv"].exists(), "o .venv foi chamado: a linha python não veio primeiro"


def test_lancador_no_worktree_acha_o_golem_local_da_pasta_principal(acervo, sessao, tmp_path):
    """O golem.local.toml é ignorado pelo git e não viaja ao worktree: vale o da pasta principal."""
    sh = _sh()
    git = shutil.which("git")
    if not git:
        pytest.skip("sem git no PATH")
    principal = acervo.raiz
    py = tmp_path / "python-da-linha" / "python"
    _repassador(py)
    _golem_local(principal, py)
    shutil.copy2(RAIZ_DO_KIT / ".gitattributes", principal / ".gitattributes")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    wt = tmp_path / "worktree-da-fase"
    identidade = ["-c", "user.name=teste", "-c", "user.email=teste@exemplo.invalid"]
    for args in (["init", "-q"], ["add", ".gitattributes", ".claude", "docs"],
                 [*identidade, "commit", "-q", "-m", "base"],
                 ["worktree", "add", "-q", str(wt)]):
        subprocess.run([git, *args], cwd=principal, check=True, capture_output=True)
    assert not (wt / "golem.local.toml").exists() and not (wt / ".venv").exists()
    _entrega_sem_aviso(_rodar_lancador(sh, wt / ".claude" / "hooks" / "gancho.sh", sessao,
                                       _path_sem_python(tmp_path), cwd=wt))


def test_lancador_le_a_linha_com_crlf_e_comentario(acervo, sessao, tmp_path):
    """O arquivo salvo em CRLF (o Bloco de Notas) e com comentário depois da aspa ainda vale."""
    sh = _sh()
    py = tmp_path / "python-da-linha" / "python"
    _repassador(py)
    _golem_local(acervo.raiz, py, crlf=True)
    assert b"\r\n" in (acervo.raiz / "golem.local.toml").read_bytes()
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    _entrega_sem_aviso(_rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao,
                                       _path_sem_python(tmp_path)))


def test_lancador_le_a_ultima_linha_sem_fim_de_linha(acervo, sessao, tmp_path):
    """A linha `python` no fim do arquivo, sem o fim de linha (o Bloco de Notas salva assim)."""
    sh = _sh()
    py = tmp_path / "python-da-linha" / "python"
    _repassador(py)
    (acervo.raiz / "golem.local.toml").write_bytes(f"python = '{py}'".encode("utf-8"))
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    _entrega_sem_aviso(_rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao,
                                       _path_sem_python(tmp_path)))


def test_lancador_recusa_a_linha_com_uma_aspa_so(acervo, sessao, tmp_path):
    """Sem a aspa de fechar, a linha não vale (R1), mesmo apontando para um Python bom: o aviso
    sai, e sem a frase da linha `python`, que é só para a linha com as duas aspas."""
    sh = _sh()
    py = tmp_path / "python-da-linha" / "python"
    _repassador(py)
    (acervo.raiz / "golem.local.toml").write_bytes(f"python = '{py}\n".encode("utf-8"))
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    saida = _rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao,
                            _path_sem_python(tmp_path))
    assert "nenhum Python 3.8+ encontrado" in saida.get("systemMessage", ""), saida
    assert "aponta para algo que não roda" not in saida.get("systemMessage", ""), saida


def test_lancador_pula_a_linha_python_que_nao_roda(acervo, sessao, tmp_path):
    """A linha aponta para um caminho que não existe: o lançador segue, em silêncio, até o PATH."""
    sh = _sh()
    _golem_local(acervo.raiz, tmp_path / "nao-existe" / "python.exe")
    bin_ = tmp_path / "bin-bom"
    _repassador(bin_ / "python3")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    ambiente = _path_sem_python(tmp_path)
    ambiente["PATH"] = str(bin_) + os.pathsep + ambiente["PATH"]
    _entrega_sem_aviso(_rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao,
                                       ambiente))


def test_lancador_acha_o_python_em_localappdata(acervo, sessao, tmp_path):
    """O instalador oficial põe o Python em `%LOCALAPPDATA%\\Programs\\Python\\Python3XY`, fora do
    PATH: o lançador o acha lá."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    _repassador(Path(ambiente["LOCALAPPDATA"]) / "Programs" / "Python" / "Python312" / "python.exe")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    _entrega_sem_aviso(_rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao,
                                       ambiente))


def test_lancador_acha_o_py_do_launcher_com_menos_3(acervo, sessao, tmp_path):
    """Só o `Launcher\\py.exe`, que repassa apenas se receber `-3` primeiro."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    py = Path(ambiente["LOCALAPPDATA"]) / "Programs" / "Python" / "Launcher" / "py.exe"
    py.parent.mkdir(parents=True)
    executavel = Path(sys.executable).as_posix()
    py.write_text(f'#!/bin/sh\n[ "$1" = "-3" ] || exit 9\nshift\nexec "{executavel}" "$@"\n',
                  encoding="utf-8", newline="\n")
    os.chmod(py, 0o755)
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    _entrega_sem_aviso(_rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao,
                                       ambiente))


def test_lancador_acha_o_python_em_programfiles(acervo, sessao, tmp_path):
    """O instalador "para todos os usuários" põe o Python em `%PROGRAMFILES%\\Python3XY`."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    _repassador(Path(ambiente["PROGRAMFILES"]) / "Python312" / "python.exe")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    _entrega_sem_aviso(_rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh", sessao,
                                       ambiente))


def test_lancador_sem_lugares_de_costume_avisa_sem_erro_de_sh(acervo, sessao, tmp_path):
    """`LOCALAPPDATA` vazio e `PROGRAMFILES` ausente (o Linux, o macOS): o aviso sai, e o stderr só
    traz a linha do próprio aviso, nenhum erro do `sh`."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    ambiente["LOCALAPPDATA"] = ""
    del ambiente["PROGRAMFILES"]
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    payload = json.dumps({"session_id": "s", "scratchpad_dir": str(sessao),
                          "tool_input": {"command": "pytest -q"}})
    r = subprocess.run(_comando_do_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh",
                                            ambiente), input=payload,
                       capture_output=True, text=True, encoding="utf-8", env=ambiente)
    assert r.returncode == 0, r.stderr[:300]
    assert "nenhum Python" in json.loads(r.stdout)["systemMessage"]
    estranhas = [l for l in r.stderr.splitlines() if l and not l.startswith("gancho das lições:")]
    assert estranhas == [], estranhas


# ------------------------------------------------- o aviso uma vez por sessão, sem Python (fase 0)


def _sem_python(sh: str, acervo, ambiente: dict, payload):
    """Roda o lançador sem nenhum Python achável. Devolve o JSON da saída, ou None se ele saiu
    calado. `payload` é um dict ou o texto exato do stdin."""
    entrada = payload if isinstance(payload, str) else json.dumps(payload)
    r = subprocess.run(_comando_do_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh",
                                            ambiente), input=entrada,
                       capture_output=True, text=True, encoding="utf-8", env=ambiente)
    assert r.returncode == 0, r.stderr[:300]
    return json.loads(r.stdout) if r.stdout.strip() else None


def _contexto(saida: dict) -> str:
    return saida["hookSpecificOutput"]["additionalContext"]


def test_aviso_sai_uma_vez_na_conversa_principal(acervo, tmp_path):
    """Duas ações da conversa principal: a primeira avisa os dois, a segunda sai calada; o log
    recebe as duas."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    acao = {"session_id": "s1", "tool_input": {"command": "ls"}}
    primeira = _sem_python(sh, acervo, ambiente, acao)
    assert "systemMessage" in primeira and "falhou" in _contexto(primeira)
    assert _sem_python(sh, acervo, ambiente, acao) is None
    log = (acervo.raiz / ".claude" / "gancho-falhas.log").read_text(encoding="utf-8")
    assert log.count("nenhum Python") == 2, log


def test_aviso_ao_subagente_sem_repetir_ao_usuario(acervo, tmp_path):
    """Depois da conversa principal, um subagente novo recebe o aviso no contexto dele, e o
    usuário não o vê de novo."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    assert _sem_python(sh, acervo, ambiente, {"session_id": "s1", "tool_input": {}}) is not None
    sub = _sem_python(sh, acervo, ambiente, {"session_id": "s1", "agent_id": "a1", "tool_input": {}})
    assert "systemMessage" not in sub, sub.get("systemMessage")
    assert "falhou" in _contexto(sub)
    assert _sem_python(sh, acervo, ambiente,
                       {"session_id": "s1", "agent_id": "a1", "tool_input": {}}) is None


def test_aviso_sem_session_id_sai_em_toda_acao(acervo, tmp_path):
    """Sem `session_id` não há como marcar a sessão: o aviso sai em toda ação, como antes."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    for _ in range(2):
        saida = _sem_python(sh, acervo, ambiente, {"tool_input": {"command": "ls"}})
        assert "systemMessage" in saida and "falhou" in _contexto(saida)
    assert list(Path(ambiente["TMPDIR"]).iterdir()) == []


def test_aviso_cita_a_linha_python_que_nao_roda(acervo, tmp_path):
    """A linha `python` aponta para um caminho que não existe, e nada mais roda: o aviso diz que é
    a linha."""
    sh = _sh()
    _golem_local(acervo.raiz, tmp_path / "nao-existe" / "python.exe")
    saida = _sem_python(sh, acervo, _path_sem_python(tmp_path), {"tool_input": {}})
    assert "linha python do golem.local.toml aponta" in saida["systemMessage"]
    assert "linha python do golem.local.toml aponta" in _contexto(saida)


def test_aviso_cita_a_licao_e_o_diagnostico(acervo, tmp_path):
    """O aviso diz onde procurou, cita a lição pelo id e manda pedir o diagnóstico."""
    sh = _sh()
    saida = _sem_python(sh, acervo, _path_sem_python(tmp_path), {"tool_input": {}})
    for campo in (saida["systemMessage"], _contexto(saida)):
        assert "sem-python-no-path-nao-e-maquina-sem-python" in campo
        assert "diagnóstico do Golem" in campo
        assert "instalador do Windows" in campo and "golem.local.toml" in campo
    assert "aponta" not in saida["systemMessage"], "sem linha python, a frase dela não entra"


def test_aviso_com_ids_hostis_nao_escapa_da_pasta(acervo, tmp_path):
    """Um `session_id` ou `agent_id` que não casa com `[A-Za-z0-9_-]{1,128}` vale como ausente:
    nenhum arquivo nasce do id, e o aviso sai como sem id.

    Os ids com `..` e barra mostram que nada sai da pasta; quem prova a validação são o de 129
    caracteres e o com ponto, que sem ela virariam marca."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    hostis = ["../../fora", "a/b", "a\\\\b", "x" * 129, "s.1"]
    antes = set(tmp_path.rglob("*"))

    def novos():
        return {p for p in set(tmp_path.rglob("*")) - antes
                if p.is_file() and p.name != "gancho-falhas.log"}

    for hostil in hostis:
        texto = '{"session_id":"%s","tool_input":{}}' % hostil
        for _ in range(2):
            saida = _sem_python(sh, acervo, ambiente, texto)
            assert "systemMessage" in saida and "falhou" in _contexto(saida), hostil
    assert novos() == set(), novos()
    # O `agent_id` hostil também não vira nome de arquivo: o agente vale como `principal`.
    for hostil in hostis:
        _sem_python(sh, acervo, ambiente,
                    '{"session_id":"s1","agent_id":"%s","tool_input":{}}' % hostil)
    assert sorted(p.name for p in novos()) == ["golem-aviso.s1", "golem-aviso.s1.principal"]
    assert all(p.parent == Path(ambiente["TMPDIR"]) for p in novos()), novos()


def test_aviso_le_o_json_com_espacos(acervo, tmp_path):
    """`"session_id" : "s1"`, com espaços em volta dos dois-pontos, ainda é lido; e um texto da
    ferramenta que traz o nome de um id (como valor, ou entre aspas escapadas) não engana."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    texto = '{"tool_input": {"command": "ls"}, "session_id" : "s1"}'
    assert _sem_python(sh, acervo, ambiente, texto) is not None
    assert _sem_python(sh, acervo, ambiente, texto) is None
    # Uma ação da conversa principal (sem `agent_id`) cujo texto traz o nome dos ids: se um deles
    # fosse lido do texto, ela viraria um "subagente" e o usuário perderia o aviso.
    principal = ('{"tool_input": {"pattern": "agent_id", "path": "src",'
                 ' "command": "echo \\"session_id\\":\\"zz\\""}, "session_id" : "s2"}')
    json.loads(principal)
    saida = _sem_python(sh, acervo, ambiente, principal)
    assert "systemMessage" in saida and "falhou" in _contexto(saida), saida
    sub = principal[:-1] + ', "agent_id" : "a1"}'
    json.loads(sub)
    saida = _sem_python(sh, acervo, ambiente, sub)
    assert "systemMessage" not in saida and "falhou" in _contexto(saida), saida
    assert _sem_python(sh, acervo, ambiente, sub) is None
    assert sorted(p.name for p in Path(ambiente["TMPDIR"]).iterdir()) == [
        "golem-aviso.s1", "golem-aviso.s1.principal",
        "golem-aviso.s2", "golem-aviso.s2.a1", "golem-aviso.s2.principal"]


def test_aviso_ao_usuario_mesmo_se_o_subagente_falhar_primeiro(acervo, tmp_path):
    """O subagente falha antes da conversa principal: ele não gasta o aviso do usuário."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    sub = _sem_python(sh, acervo, ambiente, {"session_id": "s1", "agent_id": "a1", "tool_input": {}})
    assert "systemMessage" not in sub and "falhou" in _contexto(sub)
    principal = _sem_python(sh, acervo, ambiente, {"session_id": "s1", "tool_input": {}})
    assert "systemMessage" in principal and "falhou" in _contexto(principal)


def test_aviso_sem_pasta_temporaria_gravavel_avisa_em_toda_acao(acervo, tmp_path):
    """A marca não pôde ser criada (a pasta temporária não existe): conta como nova, e o aviso sai
    em vez de calar a sessão inteira."""
    sh = _sh()
    ambiente = _path_sem_python(tmp_path)
    ambiente["TMPDIR"] = str(tmp_path / "nao-existe")
    for _ in range(2):
        saida = _sem_python(sh, acervo, ambiente, {"session_id": "s1", "tool_input": {}})
        assert "systemMessage" in saida and "falhou" in _contexto(saida)


def test_o_comando_exato_do_settings_json_entrega(acervo, tmp_path):
    """Roda o `command` de cada gancho do `.claude/settings.json` como o Claude Code roda: pelo
    `sh`, com `CLAUDE_PROJECT_DIR` apontando para o projeto e a pasta corrente em outro lugar.

    Um caminho errado no settings.json não dá erro de sintaxe: cai no `|| printf` ("quebrou").
    """
    sh = _sh()
    _repassador(acervo.raiz / ".venv" / "bin" / "python")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    config = json.loads((RAIZ_DO_KIT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    entradas = config["hooks"]["PreToolUse"]
    matchers = {e["matcher"] for e in entradas}
    assert any("Edit" in m and "Write" in m for m in matchers), matchers
    assert any("Bash" in m for m in matchers), matchers
    fora = tmp_path / "outra-pasta"
    fora.mkdir()
    for i, entrada in enumerate(entradas):
        for gancho_ in entrada["hooks"]:
            scratch = tmp_path / f"sessao-{i}"
            scratch.mkdir(exist_ok=True)
            payload = json.dumps({"session_id": "s", "scratchpad_dir": str(scratch),
                                  "tool_input": {"command": "pytest -q"}})
            r = subprocess.run([sh, "-c", gancho_["command"]], input=payload,
                               capture_output=True, text=True, encoding="utf-8", cwd=fora,
                               env={**AMBIENTE, "CLAUDE_PROJECT_DIR": str(acervo.raiz)})
            assert r.returncode == 0, r.stderr[:300]
            saida = json.loads(r.stdout)
            assert "systemMessage" not in saida, (entrada["matcher"], saida.get("systemMessage"))
            assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["so-no-pytest"]


# ------------------------------------------------- o golem.toml: desligado e teto (fase 1)


def _golem_toml(pasta: Path, texto: str, crlf: bool = False) -> None:
    (pasta / "golem.toml").write_bytes((texto.replace("\n", "\r\n") if crlf else texto)
                                       .encode("utf-8"))


def _rodar_cru(sh: str, acervo, ambiente: dict) -> subprocess.CompletedProcess:
    payload = json.dumps({"session_id": "t1", "tool_input": {"command": "pytest -q"}})
    return subprocess.run(_comando_do_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh",
                                               ambiente), input=payload, capture_output=True,
                          text=True, encoding="utf-8", env=ambiente)


def test_lancador_com_gancho_desligado_sai_calado_sem_python(acervo, tmp_path):
    """Sem Python nenhum, `gancho = "desligado"`: nem aviso, nem log, nem erro."""
    sh = _sh()
    _golem_toml(acervo.raiz, '# o modo sem Python\ngancho = "desligado"\n')
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    r = _rodar_cru(sh, acervo, _path_sem_python(tmp_path))
    assert (r.returncode, r.stdout, r.stderr) == (0, "", ""), (r.returncode, r.stdout, r.stderr)
    assert not (acervo.raiz / ".claude" / "gancho-falhas.log").exists()


def test_lancador_com_gancho_desligado_nao_roda_o_python(acervo, tmp_path):
    """Com um Python bom no `.venv`, o desligado sai antes de procurá-lo: o marcador não aparece."""
    sh = _sh()
    marcador = tmp_path / "rodou.txt"
    py = acervo.raiz / ".venv" / "bin" / "python"
    py.parent.mkdir(parents=True)
    py.write_text(f'#!/bin/sh\necho rodou >> "{marcador.as_posix()}"\n'
                  f'exec "{Path(sys.executable).as_posix()}" "$@"\n', encoding="utf-8", newline="\n")
    os.chmod(py, 0o755)
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    ambiente = _path_sem_python(tmp_path)
    assert ids_de(_contexto(json.loads(_rodar_cru(sh, acervo, ambiente).stdout))) == ["so-no-pytest"]
    assert marcador.is_file(), "o repassador não grava o marcador: o teste não prova nada"
    marcador.unlink()
    _golem_toml(acervo.raiz, "gancho = 'desligado'\n")
    r = _rodar_cru(sh, acervo, ambiente)
    assert (r.returncode, r.stdout) == (0, ""), r.stdout
    assert not marcador.exists(), "o desligado rodou o Python"


def test_lancador_le_o_desligado_com_aspas_simples_crlf_e_comentario(acervo, tmp_path):
    """A última linha `gancho` vale; o `gancho_teto` que vem depois dela não conta como `gancho`."""
    sh = _sh()
    _golem_toml(acervo.raiz, 'gancho = "ligado"\n  gancho = \'desligado\'   # sem Python\n'
                             "gancho_teto = 1\n", crlf=True)
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    ambiente = _path_sem_python(tmp_path)
    r = _rodar_cru(sh, acervo, ambiente)
    assert (r.returncode, r.stdout, r.stderr) == (0, "", ""), (r.stdout, r.stderr)
    # O `\r` logo depois da aspa (nada antes dele) e o comentário colado no valor.
    for texto, crlf in (('gancho = "desligado"\n', True), ("gancho = 'desligado'#x\n", False)):
        _golem_toml(acervo.raiz, texto, crlf=crlf)
        r = _rodar_cru(sh, acervo, ambiente)
        assert (r.returncode, r.stdout, r.stderr) == (0, "", ""), (texto, r.stdout, r.stderr)


def test_lancador_com_outro_valor_de_gancho_segue(acervo, tmp_path):
    sh = _sh()
    _repassador(acervo.raiz / ".venv" / "bin" / "python")
    acervo.licao("so-no-pytest", gatilhos=[r"'\bpytest\b'"])
    acervo.gerar()
    ambiente = _path_sem_python(tmp_path)
    for i, texto in enumerate([
        'gancho = "ligado"\n',
        "gancho = desligado\n",                          # sem aspas: não vale (o aplicar acusa)
        'gancho = "desligado"\ngancho = "ligado"\n',     # a última linha vale
    ]):
        _golem_toml(acervo.raiz, texto)
        sessao = tmp_path / f"sessao-{i}"
        sessao.mkdir()
        _entrega_sem_aviso(_rodar_lancador(sh, acervo.raiz / ".claude" / "hooks" / "gancho.sh",
                                           sessao, ambiente))


def _quantas_chegam(acervo, sessao, n_licoes: int = 6) -> int:
    for n in range(n_licoes):
        acervo.licao(f"processo-{n:02d}", "processo")
    acervo.gerar()
    return len(ids_de(acervo.invocar({"file_path": "specs/x.md"}, sessao)))


def test_teto_vem_da_linha_gancho_teto(acervo, sessao):
    _golem_toml(acervo.raiz, 'receita = "completo"\ngancho_teto = 1\n')
    assert _quantas_chegam(acervo, sessao) == 1


def test_teto_sem_golem_toml_e_o_da_economico(acervo, sessao):
    assert _quantas_chegam(acervo, sessao) == 2


def test_teto_da_receita_completo_e_4(acervo, sessao):
    _golem_toml(acervo.raiz, 'receita = "completo"\n')
    assert _quantas_chegam(acervo, sessao) == 4


def test_golem_toml_com_erro_o_gancho_usa_o_teto_padrao(acervo, sessao):
    _golem_toml(acervo.raiz, 'receita = "completo"\nrevisr = "nunca"\n')
    assert _quantas_chegam(acervo, sessao) == 2


# ------------------------------------------------- o Studio MCP do Roblox (fase 2)

def _casa_matcher(matcher: str, ferramenta: str) -> bool:
    """Os dois casos da regra do Claude Code para o `matcher` que o kit usa (docs, hooks, "Matcher
    patterns"): só com letras, dígitos, `_`, `-`, espaço, `,` e `|`, é uma lista de nomes exatos;
    com qualquer outro caractere, é uma expressão regular sem âncora. O terceiro caso, `"*"` ou
    vazio (casa com tudo), o kit não usa e a função não cobre."""
    if re.fullmatch(r"[A-Za-z0-9_\-, |]*", matcher):
        return ferramenta in {n.strip() for n in re.split(r"[|,]", matcher)}
    return re.search(matcher, ferramenta) is not None


def _entrada_do_studio() -> dict:
    config = json.loads((RAIZ_DO_KIT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    entradas = config["hooks"]["PreToolUse"]
    achadas = [e for e in entradas if _casa_matcher(e["matcher"], "mcp__Roblox_Studio__multi_edit")]
    assert len(achadas) == 1, [e["matcher"] for e in entradas]
    return achadas[0]


def test_multi_edit_num_script_do_place_acende_codigo(acervo, sessao):
    """O `multi_edit` manda o caminho do script em `file_path`, com pontos (G2, resposta 2)."""
    acervo.licao("da-area-codigo", "codigo")
    acervo.gerar()
    entrada = {"file_path": "game.ServerScriptService.Moedas", "className": "ModuleScript",
               "edits": [{"old_string": "", "new_string": "return {}"}],
               "datamodel_type": "Edit", "studio_id": "x"}
    assert ids_de(acervo.invocar(entrada, sessao)) == ["da-area-codigo"]


def test_execute_luau_chega_aos_gatilhos(acervo, sessao):
    """O `execute_luau` manda o Luau em `code`, que vale como um comando (G2, resposta 2)."""
    acervo.licao("do-executor", gatilhos=[r"'\bGolemTestes\b'"])
    acervo.gerar()
    entrada = {"code": 'require(game.ServerStorage.GolemTestes.Executor).rodar()',
               "datamodel_type": "Server", "studio_id": "x"}
    assert ids_de(acervo.invocar(entrada, sessao)) == ["do-executor"]


def test_execute_luau_que_cria_script_acende_codigo(acervo, tmp_path):
    """O agente também cria um script pelo `execute_luau`, sem caminho (verificação manual 1)."""
    acervo.licao("da-area-codigo", "codigo")
    acervo.gerar()
    casos = [('local s = Instance.new("Script")\ns.Name = "Loja"', ["da-area-codigo"]),
             ('game.ServerScriptService.Loja.Source = "print(1)"', ["da-area-codigo"]),
             ("return require(game.ServerStorage.GolemTestes.Executor).rodar()", []),
             ("if game.ServerStorage.Moedas.Source == x then return 1 end", []),
             ('python -c "obj.source = 1"', [])]
    for n, (codigo, esperado) in enumerate(casos):
        nova = tmp_path / f"sessao-{n}"
        nova.mkdir()
        entrada = {"code": codigo, "datamodel_type": "Edit", "studio_id": "x"}
        assert ids_de(acervo.invocar(entrada, nova)) == esperado, codigo


def test_matcher_do_studio_casa_so_com_edicao_e_execucao():
    matcher = _entrada_do_studio()["matcher"]
    for ferramenta in ("mcp__Roblox_Studio__multi_edit", "mcp__Roblox_Studio__execute_luau"):
        assert _casa_matcher(matcher, ferramenta), (matcher, ferramenta)
    for ferramenta in ("mcp__Roblox_Studio__script_read", "mcp__Roblox_Studio__save_place",
                       "Edit", "Bash", "mcp__Roblox_Studio__multi_edit_x"):
        assert not _casa_matcher(matcher, ferramenta), (matcher, ferramenta)


def test_settings_tem_a_entrada_do_studio_com_o_mesmo_comando():
    config = json.loads((RAIZ_DO_KIT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    entradas = config["hooks"]["PreToolUse"]
    assert len(entradas) == 3, [e["matcher"] for e in entradas]
    studio = _entrada_do_studio()["hooks"]
    for outra in entradas:
        assert outra["hooks"] == studio, outra["matcher"]


def test_pasta_workspace_num_arquivo_nao_acende_codigo(acervo, sessao):
    """O trecho é `game.Workspace`: uma pasta comum chamada Workspace não é o place."""
    acervo.licao("da-area-codigo", "codigo")
    acervo.gerar()
    assert acervo.invocar({"file_path": "C:/x/Workspace/notas.md"}, sessao) == ""
    assert ids_de(acervo.invocar({"file_path": "game.Workspace.Porta"}, sessao)) == ["da-area-codigo"]


def test_licoes_de_exemplo_do_roblox_chegam_pelo_studio_mcp(acervo, tmp_path):
    """As lições de `templates/roblox/licoes/`, copiadas para o `docs/licoes/` de um projeto, chegam
    pelo gatilho: a do executor num `execute_luau`, a do Ctrl+Z num `multi_edit` (fase 2, R7)."""
    for licao in sorted((RAIZ_DO_KIT / "templates" / "roblox" / "licoes").glob("*.md")):
        shutil.copy2(licao, acervo.raiz / "docs" / "licoes" / licao.name)
    acervo.gerar()
    assert acervo.rodar_regua("--conferir").returncode == 0
    executor = "os-testes-do-place-so-valem-com-o-jogo-ligado"
    ctrl_z = "o-ctrl-z-nao-desfaz-o-texto-que-o-agente-escreveu"

    def recebe(entrada: dict, nome: str) -> list:
        sessao = tmp_path / nome     # uma sessão nova por ação: cada lição chega uma vez por sessão
        sessao.mkdir()
        return ids_de(acervo.invocar(entrada, sessao))

    # Cada gatilho da lição do executor, sozinho.
    so_golem = 'return require(game:GetService("ServerStorage").GolemTestes.Executor).rodar()'
    so_require = "return require(game.ServerStorage.Moedas)"
    assert executor in recebe({"code": so_golem, "datamodel_type": "Server"}, "s1")
    assert executor in recebe({"code": so_require, "datamodel_type": "Edit"}, "s2")
    # A do Ctrl+Z chega pelo gatilho num `multi_edit`, e não pela área: um arquivo em `src/` também
    # acende `codigo`, e ela não pode vir com ele.
    editar = {"file_path": "game.ServerStorage.Moedas", "datamodel_type": "Edit", "studio_id": "x",
              "edits": [{"old_string": "return 1", "new_string": "return 2"}]}
    assert ctrl_z in recebe(editar, "s3")
    assert ctrl_z not in recebe({"file_path": "src/loja.luau"}, "s4")
    assert ctrl_z not in recebe({"code": 'game.ServerStorage.Teste.Name = "x"'}, "s5")


def test_riscos_do_roblox_chegam_num_multi_edit(acervo, sessao):
    """A lista de riscos de `templates/roblox/regras-de-area.md`, copiada para o projeto, chega
    inteira a quem edita um script do place (fase 2, R7)."""
    modelo = RAIZ_DO_KIT / "templates" / "roblox" / "regras-de-area.md"
    shutil.copy2(modelo, acervo.raiz / "docs" / "regras-de-area.md")
    titulos = re.findall(r"^## (Regra \d+ — .+)$", modelo.read_text(encoding="utf-8"), re.M)
    assert 5 <= len(titulos) <= 8, titulos
    acervo.gerar()
    entrada = {"file_path": "game.ServerScriptService.Loja", "datamodel_type": "Edit",
               "studio_id": "x", "edits": [{"old_string": "", "new_string": "return {}"}]}
    texto = acervo.invocar(entrada, sessao)
    for titulo in titulos:
        assert f"**{titulo}**" in texto, titulo
    # Cada regra traz a própria fonte: um link da documentação da Roblox dentro do bloco dela.
    blocos = re.split(r"\n(?=## Regra )", modelo.read_text(encoding="utf-8"))[1:]
    assert len(blocos) == len(titulos)
    for bloco in blocos:
        assert "https://create.roblox.com/docs/" in bloco, bloco.splitlines()[0]


# ------------------------------------------- o modo plugin (fase 3, o Golem central)


def _rodar_do_plugin(sh: str, plugin, sessao: Path, ambiente: dict, cwd: Path) -> dict:
    """O gancho DO KIT (o plugin), com o JSON de um `pytest -q`; {} se ele não disse nada."""
    return _rodar_lancador(sh, plugin.kit / ".claude" / "hooks" / "gancho.sh", sessao, ambiente,
                           cwd=cwd)


def test_plugin_entrega_a_licao_do_projeto_pelo_claude_project_dir(plugin, sessao, tmp_path):
    """O harness passa o `CLAUDE_PROJECT_DIR` do projeto: a lição vem do projeto, e não do kit."""
    sh = _sh()
    _repassador(plugin.projeto / ".venv" / "bin" / "python")
    fora = tmp_path / "fora"
    fora.mkdir()
    saida = _rodar_do_plugin(sh, plugin, sessao,
                             {**plugin.env, "CLAUDE_PROJECT_DIR": str(plugin.projeto)}, cwd=fora)
    assert "systemMessage" not in saida, saida.get("systemMessage")
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["licao-do-projeto"]


def test_no_proprio_kit_com_o_manifesto_o_central_nao_conta(plugin, sessao):
    """O kit com o manifesto e a sessão nele (quem desenvolve o kit): o central fica de fora."""
    sh = _sh()
    _repassador(plugin.kit / ".venv" / "bin" / "python")
    plugin.central.mkdir()
    (plugin.central / "golem.toml").write_text('gancho = "desligado"\n', encoding="utf-8")
    ambiente = {**plugin.env, "CLAUDE_PROJECT_DIR": str(plugin.kit)}
    saida = _rodar_do_plugin(sh, plugin, sessao, ambiente, cwd=plugin.kit)
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["licao-do-kit"]


def test_plugin_a_linha_python_do_projeto_vence_a_do_central(plugin, sessao, tmp_path):
    """A ordem da linha `python`: a do projeto, antes da do central (que aqui não roda)."""
    sh = _sh()
    plugin.central.mkdir()
    (plugin.central / "golem.local.toml").write_text("python = '/nao/existe/python'\n",
                                                     encoding="utf-8")
    (plugin.projeto / "golem.local.toml").write_text(
        f"python = '{Path(sys.executable).as_posix()}'\n", encoding="utf-8")
    ambiente = {**_path_sem_python(tmp_path), "GOLEM_CENTRAL": str(plugin.central),
                "CLAUDE_PROJECT_DIR": str(plugin.projeto)}
    saida = _rodar_do_plugin(sh, plugin, sessao, ambiente, cwd=plugin.projeto)
    assert "systemMessage" not in saida, saida.get("systemMessage")
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["licao-do-projeto"]


def test_plugin_sem_claude_project_dir_usa_o_git_da_pasta_corrente(plugin, sessao):
    """Pelo Bash (a `licao`, o `diagnostico`), sem a variável: a pasta corrente acha o projeto."""
    sh = _sh()
    _repassador(plugin.projeto / ".venv" / "bin" / "python")
    saida = _rodar_do_plugin(sh, plugin, sessao, plugin.env, cwd=plugin.projeto / "docs")
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["licao-do-projeto"]


def test_plugin_com_claude_project_dir_que_nao_existe_nao_quebra(plugin, sessao, tmp_path):
    sh = _sh()
    _repassador(plugin.projeto / ".venv" / "bin" / "python")
    ambiente = {**plugin.env, "CLAUDE_PROJECT_DIR": str(tmp_path / "nao-existe")}
    saida = _rodar_do_plugin(sh, plugin, sessao, ambiente, cwd=plugin.projeto)
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["licao-do-projeto"]


def test_plugin_o_central_desliga_e_o_projeto_religa(plugin, sessao):
    """O `golem.toml` do central vale por baixo do do projeto: a linha `gancho` do projeto vence."""
    sh = _sh()
    _repassador(plugin.projeto / ".venv" / "bin" / "python")
    plugin.central.mkdir()
    (plugin.central / "golem.toml").write_text('gancho = "desligado"\n', encoding="utf-8")
    ambiente = {**plugin.env, "CLAUDE_PROJECT_DIR": str(plugin.projeto)}
    assert _rodar_do_plugin(sh, plugin, sessao, ambiente, cwd=plugin.projeto) == {}
    (plugin.projeto / "golem.toml").write_text('gancho = "ligado"\n', encoding="utf-8")
    saida = _rodar_do_plugin(sh, plugin, sessao, ambiente, cwd=plugin.projeto)
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["licao-do-projeto"]


def test_plugin_acha_o_python_so_no_golem_local_toml_do_central(plugin, sessao, tmp_path):
    """Um Python só, no central: o PATH só tem Pythons quebrados e o projeto não tem `.venv`."""
    sh = _sh()
    plugin.central.mkdir()
    (plugin.central / "golem.local.toml").write_text(
        f"python = '{Path(sys.executable).as_posix()}'\n", encoding="utf-8")
    ambiente = {**_path_sem_python(tmp_path), "GOLEM_CENTRAL": str(plugin.central),
                "CLAUDE_PROJECT_DIR": str(plugin.projeto)}
    saida = _rodar_do_plugin(sh, plugin, sessao, ambiente, cwd=plugin.projeto)
    assert "systemMessage" not in saida, saida.get("systemMessage")
    assert ids_de(saida["hookSpecificOutput"]["additionalContext"]) == ["licao-do-projeto"]


def test_fora_do_modo_plugin_o_central_nao_conta(plugin, sessao, tmp_path):
    """Sem o manifesto (o kit copiado no projeto, o Codex), o central é ignorado: o Python que só
    ele tem não é achado, e o aviso de "nenhum Python" sai."""
    sh = _sh()
    (plugin.kit / ".claude-plugin" / "plugin.json").unlink()
    plugin.central.mkdir()
    (plugin.central / "golem.local.toml").write_text(
        f"python = '{Path(sys.executable).as_posix()}'\n", encoding="utf-8")
    ambiente = {**_path_sem_python(tmp_path), "GOLEM_CENTRAL": str(plugin.central),
                "CLAUDE_PROJECT_DIR": str(plugin.projeto)}
    saida = _rodar_do_plugin(sh, plugin, sessao, ambiente, cwd=plugin.projeto)
    assert "nenhum Python" in saida.get("systemMessage", ""), saida


def test_o_central_e_o_mesmo_no_sh_e_no_python(plugin, sessao, tmp_path):
    """Sem `GOLEM_CENTRAL`, os dois usam o `$HOME/Golem`, mesmo com o `USERPROFILE` noutro lugar."""
    sh = _sh()
    _repassador(plugin.projeto / ".venv" / "bin" / "python")
    casa, perfil = tmp_path / "casa", tmp_path / "perfil"
    (casa / "Golem").mkdir(parents=True)
    perfil.mkdir()
    (casa / "Golem" / "golem.toml").write_text('gancho = "desligado"\n', encoding="utf-8")
    ambiente = {k: v for k, v in plugin.env.items() if k != "GOLEM_CENTRAL"}
    ambiente.update(HOME=str(casa), USERPROFILE=str(perfil), CLAUDE_PROJECT_DIR=str(plugin.projeto))
    assert _rodar_do_plugin(sh, plugin, sessao, ambiente, cwd=plugin.projeto) == {}
    r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); "
                        "import golem; print(golem.central())", str(plugin.kit / ".claude")],
                       capture_output=True, text=True, encoding="utf-8", env=ambiente)
    assert Path(r.stdout.strip()).resolve() == (casa / "Golem").resolve(), r.stdout + r.stderr


def test_o_py_le_as_licoes_do_claude_project_dir(plugin, sessao):
    """O `licoes_relevantes.py` do kit, com o `CLAUDE_PROJECT_DIR` do projeto, lê as lições do projeto."""
    payload = json.dumps({"session_id": "s", "scratchpad_dir": str(sessao),
                          "tool_input": {"command": "pytest -q"}})
    script = plugin.kit / ".claude" / "hooks" / "licoes_relevantes.py"
    r = subprocess.run([sys.executable, str(script)], input=payload, capture_output=True,
                       text=True, encoding="utf-8",
                       env={**plugin.env, "CLAUDE_PROJECT_DIR": str(plugin.projeto)})
    assert ids_de(contexto_de(r)) == ["licao-do-projeto"]


# ------------------------------------------- o acervo geral (fase 4b, o Golem central)


def _geral(plugin, *licoes, gerar: bool = True) -> None:
    """Lições no acervo geral (`<central>/docs/licoes/`), cada uma (id, gatilho), e o índice dele
    pela régua do kit rodada com a pasta corrente no central, que não é git."""
    for ident, gatilho in licoes:
        escrever_licao(plugin.central, ident, gatilho)
    if gerar:
        r = plugin.rodar("regua.py", "--gerar", cwd=plugin.central)
        assert r.returncode == 0, r.stdout + r.stderr


def _no_projeto(plugin, sessao: Path, comando, raiz=None, env=None) -> str:
    """O `additionalContext` do gancho DO KIT (o `gancho.sh`), com o `CLAUDE_PROJECT_DIR` no projeto
    (ou em `raiz`) e o `GOLEM_CENTRAL` no central; '' se ele não disse nada. `comando` também pode
    ser o `tool_input` inteiro."""
    raiz = raiz or plugin.projeto
    _repassador(raiz / ".venv" / "bin" / "python")
    ambiente = {**(env or plugin.env), "CLAUDE_PROJECT_DIR": str(raiz)}
    payload = json.dumps({"session_id": "s", "scratchpad_dir": str(sessao),
                          "tool_input": comando if isinstance(comando, dict)
                          else {"command": comando}})
    lancador = plugin.kit / ".claude" / "hooks" / "gancho.sh"
    r = subprocess.run(_comando_do_lancador(_sh(), lancador, ambiente), input=payload,
                       capture_output=True, text=True, encoding="utf-8", env=ambiente, cwd=raiz)
    assert r.returncode == 0, r.stderr[:300]
    if not r.stdout.strip():
        return ""
    saida = json.loads(r.stdout)
    assert "systemMessage" not in saida, saida.get("systemMessage")
    return saida["hookSpecificOutput"]["additionalContext"]


GERAL = "Lições do acervo geral"


def test_geral_chega_no_bloco_dele_com_o_sinal_do_geral(plugin, sessao):
    _geral(plugin, ("so-no-geral", r"'\bcomando-geral\b'"))
    texto = _no_projeto(plugin, sessao, "comando-geral")
    assert ids_de(texto) == ["so-no-geral"]
    assert GERAL in texto and (plugin.central / "docs" / "licoes").as_posix() in texto
    assert "armadilhas que valem para todo projeto" in texto, texto
    assert "armadilhas registradas neste projeto" not in texto, "a geral não é do projeto"
    assert "sinal de so-no-geral" in texto


def test_o_mesmo_id_nos_dois_vale_o_do_projeto(plugin, sessao):
    _geral(plugin, ("licao-do-projeto", r"'\bpytest\b'"))
    arq = plugin.central / "docs" / "licoes" / "licao-do-projeto.md"
    arq.write_text(arq.read_text(encoding="utf-8").replace("sinal de", "sinal geral de"),
                   encoding="utf-8")
    texto = _no_projeto(plugin, sessao, "pytest -q")
    assert ids_de(texto) == ["licao-do-projeto"]
    assert "sinal de licao-do-projeto" in texto and "sinal geral" not in texto
    assert GERAL not in texto


def test_a_geral_de_mesmo_id_nao_entra_nem_quando_so_ela_casa(plugin, sessao, tmp_path):
    """A geral de mesmo id fica de fora mesmo com outro gatilho (a lição do projeto mudada depois da
    subida), e mesmo sem a marca da sessão, que de outro jeito deduplicaria pelo id."""
    _geral(plugin, ("licao-do-projeto", r"'\bcomando-geral\b'"))
    assert _no_projeto(plugin, sessao, "comando-geral") == ""
    payload = json.dumps({"tool_input": {"command": "comando-geral"}})   # sem sessão: sem marca
    script = plugin.kit / ".claude" / "hooks" / "licoes_relevantes.py"
    r = subprocess.run([sys.executable, str(script)], input=payload, capture_output=True,
                       text=True, encoding="utf-8",
                       env={**plugin.env, "CLAUDE_PROJECT_DIR": str(plugin.projeto)})
    assert contexto_de(r) == ""


def test_a_geral_por_gatilho_vem_antes_da_do_projeto_pela_area(plugin, sessao):
    (plugin.projeto / "golem.toml").write_text("gancho_teto = 1\n", encoding="utf-8")
    (plugin.projeto / "docs" / "licoes" / "projeto-pela-area.md").write_text(
        "---\nid: projeto-pela-area\ndata: 2026-01-01\narea: deploy\ntipo: armadilha\n"
        'custo: "x"\ngatilho: "x"\nrefs:\n  - x\n---\n\n**O que se achava:** x.\n\n'
        "**O que é:** y.\n\n**Como perceber da próxima vez:** sinal de projeto-pela-area.\n",
        encoding="utf-8")
    subprocess.run(["git", "add", "docs"], cwd=plugin.projeto, check=True, capture_output=True)
    assert plugin.rodar("regua.py", "--gerar").returncode == 0
    _geral(plugin, ("geral-pelo-gatilho", r"'\bcomando-geral\b'"))
    assert ids_de(_no_projeto(plugin, sessao, "docker ps && comando-geral")) == ["geral-pelo-gatilho"]
    assert ids_de(_no_projeto(plugin, sessao, "docker ps && comando-geral")) == ["projeto-pela-area"]


def test_os_dois_defasados_dao_os_dois_avisos_uma_vez(plugin, sessao):
    """A marca do aviso do geral é outra: o do projeto não cala o do geral, nem na mesma ação."""
    escrever_licao(plugin.projeto, "projeto-nova", r"'\bcomando-geral\b'")
    _geral(plugin, ("geral-velha", r"'\boutro-comando\b'"))
    _geral(plugin, ("geral-nova", r"'\bcomando-geral\b'"), gerar=False)
    texto = _no_projeto(plugin, sessao, "comando-geral")
    assert "O índice de lições (" in texto and "O índice do acervo geral" in texto
    assert texto.count("está defasado") == 2
    texto = _no_projeto(plugin, sessao, "ls")
    assert "está defasado" not in texto, "cada aviso sai uma vez por sessão"


def test_sem_golem_central_no_ambiente_o_central_e_o_da_casa(plugin, sessao):
    """O caminho de todo usuário: o `gancho.sh` monta o `$HOME/Golem` e o passa ao `.py`."""
    _geral(plugin, ("so-no-geral", r"'\bcomando-geral\b'"))
    ambiente = {k: v for k, v in plugin.env.items() if k != "GOLEM_CENTRAL"}
    ambiente["HOME"] = str(plugin.central.parent)
    texto = _no_projeto(plugin, sessao, "comando-geral", env=ambiente)
    assert ids_de(texto) == ["so-no-geral"] and GERAL in texto


def test_o_aviso_de_corte_conta_tambem_as_licoes_gerais(plugin, sessao):
    (plugin.projeto / "docs" / "regras-de-area.md").write_text(
        "## Regra 1 — Longa\nareas: deploy\n\n" + "x" * 10_000 + "\n", encoding="utf-8")
    _geral(plugin, ("so-no-geral", r"'\bpytest\b'"))
    texto = _no_projeto(plugin, sessao, "docker ps && pytest -q")
    assert ids_de(texto) == ["licao-do-projeto", "so-no-geral"]
    assert texto.startswith(AVISO_DE_CORTE) and "1 regra(s) de área e 2 lição(ões)" in texto


def test_sete_regras_de_gosto_cabem_com_o_roblox(plugin, sessao, gancho, regua):
    """O pior caso da receita padrão: as sete do Roblox, as de gosto no limite da régua e as duas
    maiores lições do kit, uma em cada acervo, com outra por vir, saem sem o corte do agente."""
    riscos = (RAIZ_DO_KIT / "templates" / "roblox" / "regras-de-area.md").read_text(encoding="utf-8")
    ultimo = max(map(int, re.findall(r"^## Regra (\d+)", riscos, re.M)))
    gosto = []
    for n in range(ultimo + 1, ultimo + 1 + regua.REGRAS_DE_GOSTO):
        falta = regua.BYTES_DA_REGRA_DE_GOSTO - len(_regra(n, "").strip().encode("utf-8")) - 2
        gosto.append(_regra(n, "x" * falta))
        assert len(gosto[-1].strip().encode("utf-8")) == regua.BYTES_DA_REGRA_DE_GOSTO
    (plugin.projeto / "docs" / "regras-de-area.md").write_text(
        riscos.rstrip() + "\n\n" + "\n".join(gosto), encoding="utf-8")

    pasta = RAIZ_DO_KIT / "docs" / "licoes"
    sinais = {a.stem: gancho.sinal_de(a.stem, pasta) for a in pasta.glob("*.md")
              if a.name != "README.md"}
    maiores = sorted(sinais, key=lambda i: -len(sinais[i].encode("utf-8")))[:2]
    (plugin.projeto / "docs" / "licoes" / "licao-do-projeto.md").unlink()
    for raiz, ident in ((plugin.projeto, maiores[0]), (plugin.central, maiores[1]),
                        (plugin.central, "z-por-vir")):
        arq = escrever_licao(raiz, ident, r"'loja\.luau$'")
        texto = arq.read_text(encoding="utf-8").replace(f"sinal de {ident}.", sinais.get(ident, "x"))
        if ident in sinais:     # com o caso e a origem reais, que entram na conta da entrega
            real = (pasta / f"{ident}.md").read_text(encoding="utf-8")
            caso = re.search(r"^gatilho: .*$", real, re.M).group(0)
            assert "\norigem: kit\n" in real
            texto = texto.replace('gatilho: "x"', "origem: kit\n" + caso)
        arq.write_text(texto, encoding="utf-8")
    for pasta_do_indice in (plugin.projeto, plugin.central):
        subprocess.run(["git", "add", "-A", "docs"], cwd=plugin.projeto, check=True,
                       capture_output=True)
        r = plugin.rodar("regua.py", "--gerar", cwd=pasta_do_indice)
        assert r.returncode == 0 and "AVISO" not in r.stderr, r.stdout + r.stderr

    texto = _no_projeto(plugin, sessao, {"file_path": "src/loja.luau"})
    assert ids_de(texto) == maiores and "(+1 ainda não vistas" in texto
    assert texto.count("**Regra ") == ultimo + regua.REGRAS_DE_GOSTO and GOSTO in texto
    assert all(sinais[i].splitlines()[0] in texto for i in maiores), "a lição saiu sem o sinal real"
    assert AVISO_DE_CORTE not in texto, len(texto.encode("utf-8"))


# ------------------------------------------- o caso da lição, contado ao usuário (fase 6c)

# O texto do R7 da fase 6c, por extenso: foi medido assim, com o Claude.
CASO = (
    'Se uma destas lições mudar o que você faz agora, conte o caso ao usuário no fim do turno, numa '
    'linha, em palavras simples e sem o nome da lição: "Da outra vez, <o que aconteceu>; por isso, '
    '<o que você fez diferente>." Da marcada `do kit`, que não foi neste projeto, comece por "Uma '
    'lição do Golem:".')
CASO_GERAL = ' Das do acervo geral, por "Uma lição de outro projeto:".'


def _com_o_caso(raiz: Path, ident: str, caso: str, antes: str = "") -> None:
    """A lição de teste com o `gatilho:` dado ('' tira a linha) e mais linhas de frontmatter."""
    arq = raiz / "docs" / "licoes" / f"{ident}.md"
    linha = f"gatilho: {caso}\n" if caso else ""
    arq.write_text(arq.read_text(encoding="utf-8").replace('gatilho: "x"\n', antes + linha),
                   encoding="utf-8")


def test_a_licao_traz_o_caso_e_a_frase_uma_vez(plugin, sessao):
    escrever_licao(plugin.projeto, "do-kit")
    _com_o_caso(plugin.projeto, "do-kit", '"o `git push` com \\"aspas\\" travou"', "origem: kit\n")
    _com_o_caso(plugin.projeto, "licao-do-projeto", '"o total saiu sem o desconto"')
    linhas = _no_projeto(plugin, sessao, "pytest -q").splitlines()
    assert ("- **licao-do-projeto** (armadilha; o caso: o total saiu sem o desconto): "
            "sinal de licao-do-projeto.") in linhas
    assert ('- **do-kit** (do kit, armadilha; o caso: o `git push` com "aspas" travou): '
            "sinal de do-kit.") in linhas
    assert linhas.count(CASO) == 1 and linhas[-2:] == ["", CASO]


def test_sem_gatilho_a_linha_da_licao_sai_como_antes(plugin, sessao):
    _com_o_caso(plugin.projeto, "licao-do-projeto", "")
    texto = _no_projeto(plugin, sessao, "pytest -q")
    assert "- **licao-do-projeto** (armadilha): sinal de licao-do-projeto." in texto.splitlines()


def test_so_com_regras_a_frase_do_caso_nao_sai(plugin, sessao):
    (plugin.projeto / "docs" / "regras-de-area.md").write_text(
        "## Regra 1 — Curta\nareas: deploy\n\nFaça assim.\n", encoding="utf-8")
    texto = _no_projeto(plugin, sessao, "docker ps")
    assert "**Regra 1 — Curta**" in texto and ids_de(texto) == []
    assert "conte o caso" not in texto


def test_com_licao_do_geral_a_frase_diz_de_outro_projeto(plugin, sessao):
    _geral(plugin, ("so-no-geral", r"'\bcomando-geral\b'"))
    linhas = _no_projeto(plugin, sessao, "comando-geral").splitlines()
    assert "- **so-no-geral** (armadilha; o caso: x): sinal de so-no-geral." in linhas
    assert linhas[-1] == CASO + CASO_GERAL


@pytest.mark.parametrize("a_mais", [0, 1])
def test_sem_espaco_o_caso_e_o_primeiro_a_sair(plugin, tmp_path, gancho, a_mais):
    """O que cabe sem o caso não passa a ser cortado por causa dele. Com o caso, a entrega vai até
    o limite, e um byte a mais o tira dos dois acervos, com a frase."""
    _geral(plugin, ("so-no-geral", r"'\bpytest\b'"))

    def entregar(tamanho_da_regra: int) -> str:
        (plugin.projeto / "docs" / "regras-de-area.md").write_text(
            "## Regra 1 — Longa\nareas: deploy\n\n" + "x" * tamanho_da_regra + "\n", encoding="utf-8")
        sessao = tmp_path / f"sessao-{tamanho_da_regra}"
        sessao.mkdir()
        return _no_projeto(plugin, sessao, "docker ps && pytest -q")

    curta = entregar(5_000)
    assert curta.endswith(CASO + CASO_GERAL)
    texto = entregar(5_000 + gancho.LIMITE_DO_AGENTE - len(curta.encode("utf-8")) + a_mais)
    assert AVISO_DE_CORTE not in texto
    if a_mais:
        assert "- **licao-do-projeto** (armadilha): sinal de licao-do-projeto." in texto.splitlines()
        assert "- **so-no-geral** (armadilha): sinal de so-no-geral." in texto.splitlines()
        assert "conte o caso" not in texto
    else:
        assert len(texto.encode("utf-8")) == gancho.LIMITE_DO_AGENTE
        assert texto.count("; o caso: x)") == 2 and texto.endswith(CASO + CASO_GERAL)


def test_a_licao_apagada_ainda_no_indice_nao_cala_as_outras(plugin, sessao):
    escrever_licao(plugin.projeto, "apagada")
    subprocess.run(["git", "add", "docs"], cwd=plugin.projeto, check=True, capture_output=True)
    assert plugin.rodar("regua.py", "--gerar").returncode == 0
    (plugin.projeto / "docs" / "licoes" / "apagada.md").unlink()
    linhas = _no_projeto(plugin, sessao, "pytest -q").splitlines()
    assert "- **apagada** (armadilha)" in linhas
    assert "- **licao-do-projeto** (armadilha; o caso: x): sinal de licao-do-projeto." in linhas


def test_no_teto_o_projeto_vem_antes_e_a_geral_na_acao_seguinte(plugin, sessao):
    (plugin.projeto / "golem.toml").write_text("gancho_teto = 1\n", encoding="utf-8")
    _geral(plugin, ("geral-do-pytest", r"'\bpytest\b'"))
    assert ids_de(_no_projeto(plugin, sessao, "pytest -q")) == ["licao-do-projeto"]
    texto = _no_projeto(plugin, sessao, "pytest -q")
    assert ids_de(texto) == ["geral-do-pytest"] and GERAL in texto


def test_geral_fora_do_indice_chega_com_o_aviso_do_geral_uma_vez(plugin, sessao):
    _geral(plugin, ("geral-velha", r"'\boutro-comando\b'"))
    _geral(plugin, ("geral-nova", r"'\bcomando-geral\b'"), gerar=False)
    texto = _no_projeto(plugin, sessao, "comando-geral")
    assert ids_de(texto) == ["geral-nova"]
    assert "O índice do acervo geral" in texto and "defasado" in texto and "geral-nova" in texto
    assert (plugin.central / ".claude" / "indice" / "licoes.yaml").as_posix() in texto
    assert "O índice de lições (" not in texto, "o índice do projeto está em dia"
    assert _no_projeto(plugin, sessao, "comando-geral") == "", "o aviso sai uma vez por sessão"


def test_indice_do_geral_cortado_varre_o_geral_e_o_projeto_segue(plugin, sessao):
    _geral(plugin, ("so-no-geral", r"'\bcomando-geral\b'"))
    indice = plugin.central / ".claude" / "indice" / "licoes.yaml"
    indice.write_text(re.sub(r"(?m)^total:.*$", "", indice.read_text(encoding="utf-8")),
                      encoding="utf-8")
    texto = _no_projeto(plugin, sessao, "pytest -q && comando-geral")
    assert ids_de(texto) == ["licao-do-projeto", "so-no-geral"]
    assert "O índice do acervo geral" in texto and "ilegível" in texto
    assert "O índice de lições (" not in texto, "o índice do projeto presta"


def test_sem_a_pasta_do_geral_a_saida_e_a_de_hoje(plugin, sessao, tmp_path):
    antes = _no_projeto(plugin, sessao, "pytest -q")
    plugin.central.mkdir()
    (plugin.central / "golem.toml").write_text("# vazio\n", encoding="utf-8")
    outra = tmp_path / "outra-sessao"
    outra.mkdir()
    assert _no_projeto(plugin, outra, "pytest -q") == antes
    assert GERAL not in antes and ids_de(antes) == ["licao-do-projeto"]


def test_fora_do_modo_plugin_o_geral_nao_chega(plugin, sessao):
    """Sem o manifesto, o `gancho.sh` não monta o central, e o `.py` confere o modo: com o
    `GOLEM_CENTRAL` no ambiente, nada do geral chega."""
    _geral(plugin, ("so-no-geral", r"'\bcomando-geral\b'"))
    (plugin.kit / ".claude-plugin" / "plugin.json").unlink()
    assert _no_projeto(plugin, sessao, "comando-geral") == ""
    payload = json.dumps({"session_id": "s2", "scratchpad_dir": str(sessao),
                          "tool_input": {"command": "comando-geral"}})
    script = plugin.kit / ".claude" / "hooks" / "licoes_relevantes.py"
    r = subprocess.run([sys.executable, str(script)], input=payload, capture_output=True,
                       text=True, encoding="utf-8",
                       env={**plugin.env, "CLAUDE_PROJECT_DIR": str(plugin.projeto)})
    assert contexto_de(r) == ""


def test_a_sessao_no_proprio_central_le_um_acervo_so(plugin, sessao):
    _geral(plugin, ("so-no-geral", r"'\bcomando-geral\b'"))
    texto = _no_projeto(plugin, sessao, "comando-geral", raiz=plugin.central)
    assert ids_de(texto) == ["so-no-geral"]
    assert GERAL not in texto and "neste projeto" in texto
