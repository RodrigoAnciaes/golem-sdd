# <Nome da fase> — Plano

> Modelo. Mora em `specs/AAAA-MM-DD-nome/plan.md`. Grupos numerados, cada um implementável e
> revisável sozinho; o último é sempre verificação. A skill `implementar-fase` executa um grupo por
> vez, com a revisão que o bloco "Como o Golem trabalha aqui" do `AGENTS.md` pede.

## G1 — <nome do grupo> (R1, R2)

- [ ] tarefa, com o arquivo que muda

> Ex.: - [ ] `src/agenda/horarios.py`: função que calcula os horários livres de um médico numa data.

**Reaproveita:** o que o grupo usa do que já existe, com o caminho | nada parecido | o parecido que não serve, e por quê

> Ex.: `src/agenda/datas.py` (`dias_uteis_entre`).

**Revisão:** a do bloco (revisor e validador por grupo, ou nada aqui com a revisão por fase) | caminho rápido (só docs ou testes: só o revisor)

## G2 — <nome do grupo> (R3)

- [ ] tarefa

> Ex.: - [ ] `src/agenda/rotas.py`: rota `GET /horarios`, com erro 400 para data inválida.

**Reaproveita:** …

## G3 — Verificação

- [ ] rodar o `validation.md` inteiro, com a saída colada
- [ ] spec e código reconciliados

## Alterações de escopo durante a fase

Quando a realidade contradiz a spec, ou quando o usuário pede algo fora do estilo aprovado: o que mudou,
por quê, quem decidiu e quando.

| Data | O que mudou | Por quê | Decidido por |
|---|---|---|---|
| Ex.: AAAA-MM-DD | intervalo de 30 para 20 minutos | as clínicas usam 20 | o usuário: "pode ser 20" |
| Ex.: AAAA-MM-DD | `calcTotal` em vez de `calcular_total` (fora do estilo) | o nome que a planilha usa | o usuário: "deixa calcTotal" |

## Estado para a retomada

Onde o trabalho parou, para a conversa seguinte ou depois de uma compactação de contexto.

> Ex.: G1 feito e revisado (sem bloqueio, valida); G2 começa pela rota.
