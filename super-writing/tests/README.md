# Testes de regressão

Conjunto de testes executáveis e casos editoriais fixos para comparar versões nas mesmas condições e impedir regressões.

## Como rodar

```bash
# Bateria automatizada completa (a partir da raiz do repositório)
python3 -m unittest discover -s super-writing/tests -p 'test_*.py' -v

# Validar integridade do grafo, links internos e índice do SKILL.md
python3 super-writing/scripts/validate_graph.py

# Verificar um caso editorial automatizado/parcial em uma saída salva
python3 super-writing/tests/casos.py ED-10 saida.txt --detalhe

# Medir métricas em transcrição SRT/WebVTT
python3 super-writing/scripts/analyze.py arquivo.srt --transcricao --json
```

## O que é verificado

- **Testes de código (`test_*.py`)**: segmentador de frases e transcrições (`test_analyze.py`), verificador de casos (`test_casos.py`), integridade do grafo e rotas (`test_graph.py`) e validação/persistência do teleprompter (`test_narracao.py`).
- **Casos editoriais (`CASOS.md`)**: 126 cenários cobrindo mensagem informal, resposta curta, texto técnico, descrição de canal e vídeo, roteiro, gancho, copy, jornalismo, argumentação, voz preservada, informação insuficiente, premissa incorreta e preservação integral de texto já excelente.
- **Marcações de verificação**: `[auto]` é checagem exata; `[parcial]` valida forma e deixa fidelidade pendente para leitura humana; sem marca, é avaliação editorial. Pendente nunca vira aprovado.

## Critério editorial mínimo

Objetivo claro em uma frase, fatos conferidos contra a fonte, abertura legível no celular, promessa paga na entrega, nenhum conjunto forte de sinais artificiais e voz preservada. Se qualquer item falhar, corrigir e conferir de novo.

## Protocolo de comparação cega entre versões (pendente de execução)

Mesmo modelo, configuração, material, ferramentas e limite de saída, em sessões limpas, com ordem A/B alternada e versão oculta do avaliador.

- **Amostra inicial**: `ED-01`, `ED-02`, `ED-17`, `ED-24` (voz e intervenção mínima), `ED-04`, `ED-05`, `ED-10` (causalidade, correção posterior e números), `ED-09`, `ED-111` (títulos e diagnóstico), `ED-112`, `ED-113`, `ED-119` (roteiro, gancho real e sincronia), além de roteiro de cinema autorizado e transcrição longa.
- **Reprovação direta**: invenção de fato, citação fabricada, inversão de sentido, número ou autoria trocados, promessa sem entrega ou fala perdida entre arquivos — sem compensação por média.
- **Registro por caso**: ID, versão, erro crítico, trecho, nota 0/1/2 por dimensão aplicável, minutos de revisão, palavras alteradas, tokens (se medidos), tempo e preferência cega.
- **Critério de melhora**: mais vitórias que derrotas, zero regressão crítica e tempo mediano de revisão igual ou menor; empate é declarado como empate.
