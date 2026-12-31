# Manutenção da skill

Sumário: Processo de melhoria · Validação com modelo fresco · Registro e rejeitadas · CI e sincronia · Poda por ablação · Travessia real.

Consultar só ao evoluir a própria skill (dispensar em escrita comum). Sem permissão de escrita, entregue apenas a proposta e o teste.

## Processo de melhoria

1. Reproduza a falha com amostra fictícia/anonimizada e classifique a origem.
2. Separe falha universal de preferência pessoal (preferência vai no perfil privado).
3. Enxugue antes de crescer: corrija, funda ou corte a regra falha antes de expandir; crie módulo novo só com problema recorrente.
4. Escreva teste reproduzível, faça a menor mudança eficaz e confira controles (canal, vídeo, mensagem curta e preservação de voz).
5. Valide em modelos menores e fortes, observe a navegação real, desfaça só o que regredir e documente no `CHANGELOG.md` com o ID do teste.

## Validação com modelo fresco

Antes de mexer em descrição, rota ou núcleo, teste em contexto limpo:
1. **Descoberta:** só com nome e descrição das 6 skills, gere 3 disparos certos por skill e 3 *near-misses*; falha vira caso em `tests/triggers.json`.
2. **Lógica:** simule passo a passo só com `SKILL.md` e árvore; ponto onde o modelo adivinha é defeito de sinal.
3. **Extremos:** teste 3–5 falhas (contradição, sem script, rota vizinha, pedido misto) antes de editar.

## Registro e propostas rejeitadas

Registro: `ID | falha | causa | escopo | teste | mudança | resultado | reversão` (ex.: `SEG-04 | 2 frases contadas como 4 | divisão em Dr./1.500 | analisador | test_analyze.py | proteger pontos | verde | reverter segmentador`).

Propostas rejeitadas (só reabrem com evidência nova):
- `2026-12-28 | dependência pesada na skill | quebra zero dependências stdlib | versão stdlib ou custo medido que pague`
- `2026-12-28 | bootstrap carregando todas as skills sempre | quebra economia do grafo | prova de menor custo fixo sem perder descoberta`
- `2026-12-28 | placar sem incerteza | IC95% pode incluir zero; usar bootstrap/teste de sinal em tests/benchmark.py | nunca`

## CI mínimo e sincronia de versão

Para publicação conjunta das seis skills (`super-writing`, `human-writing`, `spoken-writing`, `script-structure`, `hook-writing`, `super-writing-video`), rode na raiz:

```bash
python3 super-writing/scripts/ci_check.py --ci --with-sibling --strict-version
```

Valida grafos, testes, prefixos e alinhamento de versão (`--check-external-links` só com rede). Evals com modelo (`tests/run_evals.py`) exigem comando configurado fora do repo; teste local não prova ganho editorial.

## Poda por ablação e travessia local

Regra só sai com medição (`tests/ablacao.py`): ablação gananciosa em dev, confirmação em held_out com piso do IC95% bootstrap acima de `-margem` (0,02) e decisão humana. Nunca ablar protegidas (invariantes, fidelidade, segurança, formato, conferência final). Manifesto registra data e modelo-alvo; trocou a geração, grupos expiram (`grupos_expirados`). `--stub` é só dry-run de encanamento. `tests/benchmark.py` mede `tokens_por_caso_aprovado` e `tokens-gate --limiar-pct 10` barra rota que engorda sem ganho.

`scripts/travessia.py` é registro local **opt-in desligado por padrão** (liga via `SUPERWRITING_TRAVESSIA=1`, `travessia.py ativar` ou `--ativar`). Grava JSONL append-only fora da skill (`$XDG_DATA_HOME/superwriting/travessia.jsonl`), nunca grava texto do usuário (allowlist fechada, só `caso_hash`) e alimenta a ablação via `resumo` e `exportar`. Desligado sai 0 sem gravar; entrada inválida sai 2; `apagar` remove o histórico.
