# Correção: o texto longo do gancho — Spec curta

Formato curto (regra 1 do `AGENTS.md`): sem borda externa, sem deploy, cabe num dia. O código do kit foi
lido em `c98b61e`.

## Objetivo

Quando o texto do gancho passa do limite do agente, ele chega cortado **com um pedido, no topo, para ler o
resto**. Nenhuma regra nem lição fica de fora em silêncio.

## Escopo

- **R1.** Se o texto a entregar passa de 10.000 bytes em UTF-8, ele abre com este aviso, numa linha só,
  seguido de uma linha em branco:
  > ⚠️ Este texto passa do limite do agente e chega cortado. Antes de continuar, leia inteiro o arquivo
  > salvo, no caminho depois de `saved to:`. Só ele traz tudo: N regra(s) de área e M lição(ões), que não
  > voltam nesta sessão.
- **R2.** Depois do aviso, o texto é o de hoje: as mesmas regras, lições e ordem. Até 10.000 bytes, a saída
  não muda.
- **R3.** Vale também para uma regra que passa do limite sozinha, para o acervo geral e para o Codex: é o
  mesmo texto, pelo mesmo caminho.
- **R4.** Os documentos dizem o que acontece: a docstring do gancho (`licoes_relevantes.py:34` e `:45`), o
  item "Tamanho" do `README.md` (`:336`), que passa a citar os dois agentes, e o `gancho_teto` do
  `docs/guia-configuracao.md` (`:57`).

**Fora:** evitar o corte (a opção B); um teto para o tamanho de cada regra; mudar o `gancho_teto`; o tamanho
do aviso "índice defasado", que lista todas as lições que faltam. Se só ele estourar o limite, o R1 sai
com "0 regra(s) de área e 0 lição(ões)", e o pedido de ler continua certo.

## A decisão de desenho

**Aprovada a opção A**, com a spec: "Aprovo a A" (o autor do kit, 2026-12-28). A mensagem que ele respondeu
dizia que a aprovação cobria também a correção preventiva diante da regra 10 e a mudança da promessa do
roteiro.

| | O que muda | A favor | Contra |
|---|---|---|---|
| **A. O aviso no topo** (recomendada; é a desta spec) | uma condição e uma linha no gancho | a menor; serve até para a regra gigante; funcionou em 9 de 9 sessões de um protótipo, no Haiku, 3 delas com esta redação (E4) | o texto segue cortado: custa uma leitura a mais e depende de o agente obedecer |
| **B. Caber no limite** | a lição que não cabe espera a ação seguinte; a regra que não cabe sai pelo título, com o pedido de ler o arquivo | o que cabe chega sem leitura a mais; é parecida com o conserto do outro projeto (abaixo) | mais código, na parte que marca o que foi entregue; a regra que não cabe depende do mesmo pedido da A; não foi testada |
| **Não mudar nada** | nada | o Opus e o Sonnet leram o resto por conta própria (E3) | o Haiku quase nunca leu (E4), e a regra some sem ninguém ver |

**A opção A muda o que o roteiro promete.** A linha da seção 7 do `docs/plano-produto.md` (`:634`) diz que o
texto "deixa de chegar pela metade". Com a A, ele ainda chega pela metade, mas avisa e diz onde está o
resto. Se ela for a escolhida, o fecho reescreve a linha. Só a B cumpre a frase como está, e só para o que
cabe.

**Descartadas:** subir o `additionalContextLimit` do Codex (só vale lá, e a documentação avisa que subir pode
piorar o desempenho do modelo); pôr no aviso a lista dos títulos (com muitas regras, ela passaria da prévia).

## A regra 10

A regra pede uma falha vista. O que há:
- **No uso do Golem, nenhuma.** A correção é preventiva (decisão 20), e a configuração do kit cabe hoje (E5).
- **Um relato de outro projeto com o mesmo método:** uma regra de área cresceu, e cerca de 50 entregas saíram
  cortadas numa semana, sem erro. O conserto deles: teto de 8.000, a lição que não cabe volta na ação seguinte,
  e a regra longa sai em resumo, com o aviso de ler o resto. Está nas notas da conversa gerente (2026-12-26);
  ninguém o conferiu na fonte.
- **Uma falha provocada em teste** (E4), num projeto montado para passar do limite.

A pergunta feita ao autor do kit foi quando corrigir ("Depois da fase 5", 2026-12-26), e não se ela cabe na
regra 10. Essa parte ficou para a aprovação desta spec (acima).

## Contexto

Medido em 2026-12-28, com o Claude Code 2.1.358, em configuração isolada.

- **E1. O limite do Claude Code** é do texto do `additionalContext`, sozinho: 10.000 caracteres passam e
  10.001 são cortados. Não conta bytes: 9.900 caracteres, quase todos "ã" (19.789 bytes), passaram. Conta
  unidades UTF-16: um texto de 5.100 caracteres, quase todos emojis de duas unidades, foi cortado. A
  documentação: https://code.claude.com/docs/en/hooks, "JSON output".
- **E2. Acima do limite, o Claude vê** "Output too large", o caminho do arquivo com o texto inteiro
  ("Full output saved to: …") e até 2.000 caracteres do começo. Nenhum pedido para ler.
- **E3. Opus e Sonnet**, com 14 regras de área e a que importa no fim: 8 sessões com corte, sem aviso (duas de
  cada modelo pedindo um arquivo, e depois duas de cada pedindo quatro), e a regra foi cumprida nas 8. Em 7, o Claude notou o corte e abriu o arquivo salvo ou o
  `docs/regras-de-area.md`; na outra, um Sonnet já tinha lido as regras. As 4 de controle também cumpriram.
- **E4. Haiku**, pedindo quatro arquivos:

  | O texto do gancho | Só regras | Regras e uma lição no fim |
  |---|---|---|
  | inteiro (controle) | 3 de 3 | 3 de 3 |
  | cortado, gancho de hoje | **1 de 5** | não medido |
  | cortado, com um aviso no topo | 3 de 3 | 6 de 6 |

  Das nove com aviso, três tinham a redação do R1, e as três abriram o arquivo salvo. As outras tinham uma
  primeira redação, que às vezes levou só ao `docs/regras-de-area.md`, onde as lições não estão. O kit não
  escolhe o modelo da conversa: quem usa o Haiku cai aqui.
- **E5. Quando se chega ao limite**, com as sete regras do modelo Roblox e as maiores lições: com 4 lições, 8.545
  caracteres; com 7, 10.327; com 10, 12.034. Regras do tamanho médio dessas (590) passam do limite com 10 na
  mesma área (teto de 4 lições) ou 12 (teto de 2). No central, com lições dos dois acervos e os dois avisos de
  índice defasado, o caso medido chega a 9.636 caracteres (9.824 bytes): cabe por pouco.
- **E6. O Codex tem limite próprio:** 2.500 tokens por gancho, contados como bytes ÷ 4, ou seja, 10.000 bytes.
  Acima disso, mostra o começo, o fim e o caminho ("Full hook output saved to: …"). Fontes:
  https://learn.chatgpt.com/docs/hooks ("Large hook output") e, no `openai/codex` em `cfbdbdc`,
  `codex-rs/hooks/src/output_spill.rs` e `codex-rs/utils/string/src/truncate.rs`. Lido, não rodado: o Codex
  não está no PATH desta máquina.
- **Por que bytes no R1:** um texto nunca tem menos bytes em UTF-8 do que unidades UTF-16, então uma conta só
  cobre os dois agentes. No Claude Code, o aviso pode sair num texto que ainda caberia (em português, uns 2%
  antes do corte). Aí não há `saved to:`, e o texto está todo ali.
- **No código:** `entregar_saida` monta e escreve o texto; as regras entram sem teto (`:635`), e a marca é
  gravada antes da saída (`:637-638`).

## Como fazer

Um grupo e o fecho, com um commit cada; a spec vai no primeiro.

1. **O aviso.** Em `entregar_saida`, antes do `json.dumps`: a constante do limite, com as fontes, a condição e a
   linha do R1. Os testes em `.claude/tests/test_gancho.py`, no padrão de
   `test_regra_de_area_chega_uma_vez_e_so_a_quem_toca_a_area`. Os textos do R4. A lição da regra 7: achava-se,
   depois das primeiras sessões, que o que o Opus e o Sonnet fazem com o corte valia para todo modelo, e o Haiku
   mostrou que não; com o índice regerado pela régua. Revisor e validador, no Opus.
2. **O fecho.** O `validation.md` com a evidência, a linha da correção no `docs/plano-produto.md`, o guardião
   sobre o diff inteiro, o PR e o PEDIDO à gerente.

## Gasto

Nenhuma chave de API. As medições usaram 38 sessões curtas pelo token de teste; a validação usa mais 6.
