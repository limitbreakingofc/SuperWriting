# Testes de regressão

Entradas fixas, comparar versões nas mesmas condições. Avaliar: qualidade editorial, precisão factual, contexto, identidade preservada, tokens carregados. Diferenciar teste executado de avaliação teórica.

Casos: mensagem informal; resposta curta; texto técnico; educacional; descrição de canal; descrição de vídeo; roteiro de cinema; roteiro YouTube; gancho; publicitário; página de vendas; argumentativo; emocional; jornalístico; revisão de texto humano; humanização de texto artificial; preservação de gírias; correção pontual; informação insuficiente; premissa incorreta; texto já excelente, preservar integralmente.

Critério de aprovação: objetivo em uma frase, fato conferido, abertura legível no celular, promessa paga, nenhum sinal forte, voz preservada. Um não, corrige e confere de novo.

Executáveis: `python3 -m unittest discover -s super-writing/tests -p 'test_*.py' -v`
Verificador de caso: `python3 super-writing/tests/casos.py ED-10 saida.txt --detalhe` (forma, fidelidade, decisão final e motivo; sem --detalhe, só a decisão). Aprovação exige forma e fidelidade; pendente não é aprovado.
Analisador: `python3 super-writing/scripts/analyze.py arquivo.srt --transcricao --json` preserva números falados e frases entre blocos.
Casos editoriais fixos com ID: tests/CASOS.md.
Grafo: `python3 scripts/validate_graph.py` e rotas em `tests/test_graph.py`; casos ED-109 a ED-116 registram arquivos obrigatórios, opcionais e dispensáveis por pedido. [auto] é exato, [parcial] confere forma e deixa fidelidade pendente.

Comparação entre versões (protocolo, ainda não executado): mesmo modelo, configuração, material, ferramentas e limite de saída, sessões limpas, ordem A/B alternada e versão oculta do avaliador; começar por ED-01, ED-02, ED-17, ED-24 (voz e intervenção mínima, correspondência exata), ED-04, ED-05, ED-10 (causalidade, correção posterior, números), ED-09, ED-111 (títulos e diagnóstico), ED-112, ED-113, ED-119 (roteiro, gancho real, sincronia), mais roteiro de cinema autorizado e transcrição longa. Erro crítico (invenção, citação fabricada, inversão, número ou autoria trocados, promessa sem entrega, fala perdida entre arquivos) reprova sem compensação por média; pendente não é aprovado. Registrar por caso: ID, versão, erro crítico, trecho, nota 0/1/2 por dimensão aplicável, minutos de revisão, palavras alteradas, tokens se medidos, tempo e preferência cega. Melhora de escrita só com mais vitórias que derrotas, sem regressão crítica e revisão mediana igual ou menor; empate declarado como empate.
