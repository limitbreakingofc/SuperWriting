# Testes de regressão

Conjunto de testes executáveis, casos editoriais fixos e avaliação de ativação (Level 1 discovery) para as duas skills (`super-writing` e `super-writing-video`).

## Como rodar

```bash
# Bateria completa da skill universal (69 testes)
python3 -m unittest discover -s super-writing/tests -p 'test_*.py' -v

# Bateria completa da skill de vídeo (23 testes: grafo, check_sync e teleprompter)
python3 -m unittest discover -s super-writing-video/tests -p 'test_*.py' -v

# Validar spec Agent Skills, orçamento (--budget), módulos órfãos, duplicatas, links e índices
python3 super-writing/scripts/validate_graph.py --budget
python3 super-writing-video/scripts/validate_graph.py --budget

# Verificar um caso editorial automatizado/parcial em uma saída salva
python3 super-writing/tests/casos.py ED-10 saida.txt --detalhe
python3 super-writing/tests/casos.py ED-127 saida.txt --detalhe

# Medir estilometria, diagnóstico por frase, gênero PT-BR, lint e preservação determinística (--diff)
python3 super-writing/scripts/analyze.py texto.md --lint --publicado --por-frase --genero noticia --json
python3 super-writing/scripts/analyze.py --diff fonte.txt rascunho.txt --json

# Benchmark científico reproduzível (10 dev + 10 held_out, pareamento cego com key.json separado)
python3 super-writing/tests/benchmark.py list
python3 super-writing/tests/benchmark.py metrics --outputs ./saidas --systems noskill v40 v41 --split held_out
python3 super-writing/tests/benchmark.py prepare --outputs ./saidas --systems v40 v41 --split held_out --seed 42 --out ./cego
python3 super-writing/tests/benchmark.py score --key ./cego/key.json --judgments ./julgamentos.json --evaluator human

# Validar sincronia integral diretor x narração
python3 super-writing-video/scripts/check_sync.py diretor.md narracao.md
```

## O que é verificado

- **Skill universal (`super-writing/tests/`)**: segmentador de frases, transcrições, estilometria (`mattr_50`, `cv_frases`, ancoragem, `variacao_aberturas`, `densidade_conectivos`, `flesch_pt`), `--por-frase`, `--genero`, `--diff`, `--baseline`/`--against` e `--lint` PT-BR (`test_analyze.py`), cartão persistente de voz (`test_voice_profile.py`), verificador de casos (`test_casos.py`), grafo universal + módulos órfãos + duplicatas + orçamento por rota e módulos divididos (`test_graph.py`), spec Agent Skills e dataset de ativação `triggers.json` (`test_triggers.py`), e harness de benchmark (`test_benchmark.py`).
- **Skill de vídeo (`super-writing-video/tests/`)**: grafo de vídeo + módulos órfãos + duplicatas (`test_graph_video.py`), sincronia determinística diretor ↔ narração (`test_sync.py`) e validação/persistência do teleprompter (`test_narracao.py`).
- **Benchmark científico (`benchmark_cases.json` + `benchmark.py`)**: 20 casos multi-gênero em PT-BR e EN separados entre desenvolvimento (`dev`) e avaliação reservada (`held_out`), mantendo avaliações cegas isoladas do fluxo normal da skill.
- **Casos editoriais (`CASOS.md`)**: 129 cenários fixos (`[auto]` exato, `[parcial]` forma verificada com fidelidade pendente, sem marca para leitura editorial). Pendente nunca vira aprovado.
