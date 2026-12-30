# Testes de regressão

Conjunto de testes executáveis, casos editoriais fixos e avaliação de ativação (Level 1 discovery) para as seis skills.

## Como rodar

```bash
# Bateria completa da skill universal
python3 -m unittest discover -s super-writing/tests -p 'test_*.py' -v

# Bateria completa da skill de vídeo (grafo, check_sync e teleprompter)
python3 -m unittest discover -s super-writing-video/tests -p 'test_*.py' -v

# Validar spec Agent Skills, orçamento (--budget), módulos órfãos, duplicatas, links e índices
# (--ci anota no formato do GitHub Actions; --check-external-links usa rede, o padrão não)
python3 super-writing/scripts/validate_graph.py --budget
python3 super-writing-video/scripts/validate_graph.py --budget
python3 super-writing/scripts/validate_graph.py --ci --check-external-links

# CI das seis skills: validate_graph + baterias + sincronia de versão
python3 super-writing/scripts/ci_check.py --ci --with-sibling

# Verificar um caso editorial automatizado/parcial em uma saída salva
python3 super-writing/tests/casos.py ED-10 saida.txt --detalhe
python3 super-writing/tests/casos.py ED-127 saida.txt --detalhe

# Medir estilometria, diagnóstico por frase, gênero PT-BR, lint e preservação determinística (--diff)
python3 super-writing/scripts/analyze.py texto.md --lint --publicado --por-frase --genero noticia --json
python3 super-writing/scripts/analyze.py --diff fonte.txt rascunho.txt --json

# Benchmark científico reproduzível (36 casos: 15 dev + 21 held_out, pareamento cego com key.json separado)
python3 super-writing/tests/benchmark.py list
python3 super-writing/tests/benchmark.py metrics --outputs ./saidas --systems noskill v40 v41 --split held_out
python3 super-writing/tests/benchmark.py prepare --outputs ./saidas --systems v40 v41 --split held_out --seed 42 --out ./cego
python3 super-writing/tests/benchmark.py score --key ./cego/key.json --judgments ./julgamentos.json --evaluator human
# A apuração sai com incerteza: erro-padrão e IC95% por bootstrap (semente fixa)
# e teste de sinal exato; placar sem isso não prova melhoria (11 a 9 em 20 não separa)

# Validar sincronia integral diretor x narração
python3 super-writing-video/scripts/check_sync.py diretor.md narracao.md
```

## Evals contra modelo de verdade (`run_evals.py`)

Triggers e execução pareada com/sem skill rodam contra um comando de modelo seu, sem chave embutida e sem dependência: o harness manda o prompt pela entrada padrão do comando e lê a resposta da saída padrão, como texto puro ou JSON com `response`, `skill`, `tokens`/`usage` e `duration_s` quando o comando reporta. Token e duração só entram se reportados; campo ausente fica `null`, nunca estimado.

```bash
# Plano sem chamar modelo nenhum: valida os dados e mostra casos, divisão e chamadas
python3 super-writing/tests/run_evals.py --dry-run

# Triggers: 3 repetições por caso, divisão dev/held-out 60/40 com semente,
# estratificada por expected_skill. Ajuste a description olhando dev; decida pelo held_out.
python3 super-writing/tests/run_evals.py --mode triggers --split held_out --reps 3 \
  --model-cmd 'seu-comando-de-modelo' --out resultados-triggers.json

# Pareada: cada caso do benchmark com o núcleo da skill e sem skill;
# saídas em saidas/com-skill/ e saidas/sem-skill/, prontas para benchmark.py
python3 super-writing/tests/run_evals.py --mode paired --split held_out \
  --model-cmd 'seu-comando-de-modelo' --out-dir saidas --out resultados-pareada.json
python3 super-writing/tests/benchmark.py prepare --outputs saidas \
  --systems sem-skill com-skill --split held_out --seed 42 --out ./cego
```

Limitações, sem maquiagem:

- **Sem modelo configurado, nada é executado.** Sem `--model-cmd` (ou `SUPERWRITING_MODEL_CMD`) e sem `--dry-run`, o harness sai com código 2 e nenhum resultado. Resultado de eval só existe com modelo de verdade do outro lado.
- **Trigger por description é um proxy.** Por padrão o prompt apresenta nome e `description` das seis skills e pede a escolha da principal. Quando o comando devolve uma lista, a primeira é a principal. O teste mede a descoberta por descrição. O roteador de cada plataforma pode escolher outra skill. Com `--raw-triggers`, o pedido vai puro, para comando de agente que já carrega as skills e reporta a escolha em JSON.
- **A comparação pareada usa o campo `skills` de cada caso e o split selado do benchmark** (`dev`/`held_out` de `benchmark_cases.json`), não um novo sorteio 60/40: conjunto reservado não se re-sorteia. A divisão 60/40 com semente vale para os 41 casos de ativação. Use uma pasta nova por execução. Se o modelo falhar ou entregar texto vazio, a avaliação sai com erro e preserva os arquivos anteriores. Não pontue uma pasta de uma execução incompleta.
- **Custo é seu.** `--dry-run` mostra quantas chamadas a execução faria antes de gastar qualquer token.

## O que é verificado

- **Skill universal (`super-writing/tests/`)**: segmentador de frases, transcrições, estilometria (`mattr_50`, `mtld`, `cv_frases`, ancoragem, `variacao_aberturas`, `densidade_conectivos`, `flesch_pt`), `--por-frase`, `--genero`, `--diff`, `--baseline`/`--against` e `--lint` PT-BR (`test_analyze.py`), cartão persistente de voz (`test_voice_profile.py`), verificador de casos (`test_casos.py`), grafo universal + módulos órfãos + duplicatas + orçamento por rota e módulos divididos (`test_graph.py`), spec Agent Skills e dataset de ativação `triggers.json` (`test_triggers.py`), e harness de benchmark (`test_benchmark.py`).
- **Skill de vídeo (`super-writing-video/tests/`)**: grafo de vídeo + módulos órfãos + duplicatas (`test_graph_video.py`), sincronia determinística diretor ↔ narração e contrato narrativo (`test_sync.py`) e validação/persistência do teleprompter (`test_narracao.py`).
- **Benchmark científico (`benchmark_cases.json` + `benchmark.py`)**: 36 casos multi-gênero em PT-BR e EN separados entre desenvolvimento (`dev`, 15) e avaliação reservada (`held_out`, 21), por escopo e modo editorial, mantendo avaliações cegas isoladas do fluxo normal da skill.
- **Casos editoriais (`CASOS.md` + `casos.py`)**: 129 cenários fixos, dos quais 23 têm alguma checagem automática em `casos.py`: 6 exatos (`[auto]`, forma e fidelidade) e 17 parciais (só forma determinística, fidelidade pendente para leitura). Os outros 106 são leitura editorial, sem checagem mecânica honesta. Pendente nunca vira aprovado.
- **Spec, CI e evals**: regras da spec Agent Skills no frontmatter, link externo e anotação de CI (`test_validate_ci.py`), harness de evals com divisão 60/40, captura de tokens/duração e dry-run que não chama modelo (`test_run_evals.py`), incerteza por bootstrap na apuração do benchmark (`test_benchmark.py`) e casos parciais novos (`test_casos_auto.py`).
