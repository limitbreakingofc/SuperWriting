# Testes de regressão

Conjunto de testes executáveis, casos editoriais fixos e avaliação de ativação (Level 1 discovery) para as duas skills (`super-writing` e `super-writing-video`).

## Como rodar

```bash
# Bateria completa da skill universal (51 testes)
python3 -m unittest discover -s super-writing/tests -p 'test_*.py' -v

# Bateria completa da skill de vídeo (23 testes: grafo, check_sync e teleprompter)
python3 -m unittest discover -s super-writing-video/tests -p 'test_*.py' -v

# Validar spec Agent Skills, orçamento de tokens, paridade de links e índices
python3 super-writing/scripts/validate_graph.py
python3 super-writing-video/scripts/validate_graph.py

# Verificar um caso editorial automatizado/parcial em uma saída salva
python3 super-writing/tests/casos.py ED-10 saida.txt --detalhe

# Medir métricas e lint editorial objetivo
python3 super-writing/scripts/analyze.py texto.md --lint --publicado --json

# Validar sincronia integral diretor x narração
python3 super-writing-video/scripts/check_sync.py diretor.md narracao.md
```

## O que é verificado

- **Skill universal (`super-writing/tests/`)**: segmentador de frases, transcrições e `--lint` (`test_analyze.py`), verificador de casos (`test_casos.py`), grafo universal (`test_graph.py`), spec Agent Skills e dataset de ativação `triggers.json` (`test_triggers.py`).
- **Skill de vídeo (`super-writing-video/tests/`)**: grafo de vídeo (`test_graph_video.py`), sincronia determinística diretor ↔ narração (`test_sync.py`) e validação/persistência do teleprompter (`test_narracao.py`).
- **Casos editoriais (`CASOS.md`)**: 126 cenários fixos (`[auto]` exato, `[parcial]` forma verificada com fidelidade pendente, sem marca para leitura editorial). Pendente nunca vira aprovado.
