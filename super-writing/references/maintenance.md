# Manutenção da skill

Consultar só ao evoluir a própria skill. Sem permissão de escrita, entregue apenas proposta e teste.

## Processo e validação

1. Reproduza a falha com amostra fictícia, separe falha universal de preferência pessoal e enxugue antes de crescer.
2. Crie teste reproduzível, faça a menor mudança eficaz, confira controles (canal, vídeo, mensagem curta, preservação de voz) e documente no `CHANGELOG.md`.
3. Antes de mudar descrição, rota ou núcleo, valide em modelo fresco: 3 disparos + 3 *near-misses* por skill (falhas vão em `tests/triggers.json`), simulação passo a passo só com `SKILL.md` e 3–5 casos extremos.

Registro: `ID | falha | causa | escopo | teste | mudança | resultado | reversão`.

Rejeitadas (só reabrem com evidência nova): dependência fora da stdlib; bootstrap carregando todas as skills sempre; placar sem incerteza (`tests/benchmark.py` usa bootstrap/teste de sinal).

## CI, ablação e travessia local

Na raiz do repo: `python3 super-writing/scripts/ci_check.py --ci --with-sibling --strict-version` (valida grafos, testes, prefixos e alinhamento das 6 skills; `--check-external-links` só com rede). Evals com modelo (`tests/run_evals.py`) exigem comando configurado fora do repo.

Poda só com medição (`tests/ablacao.py`): dev + held_out com piso do IC95% bootstrap acima de `-0,02`, nunca ablar protegidas (invariantes, fidelidade, segurança, formato, conferência final), revalidar ao trocar geração do modelo (`grupos_expirados`). `tests/benchmark.py` mede `tokens_por_caso_aprovado` e `tokens-gate --limiar-pct 10`.

`scripts/travessia.py` é registro local **opt-in desligado por padrão** (`SUPERWRITING_TRAVESSIA=1`, `ativar` ou `--ativar`), grava JSONL fora da skill sem conteúdo do usuário (allowlist fechada) e alimenta a ablação via `resumo`/`exportar`.
