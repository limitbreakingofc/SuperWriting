# Testes de regressão

Entradas fixas, comparar versões nas mesmas condições. Avaliar: qualidade editorial, precisão factual, contexto, identidade preservada, tokens carregados. Diferenciar teste executado de avaliação teórica.

Casos: mensagem informal; resposta curta; texto técnico; educacional; descrição de canal; descrição de vídeo; roteiro de cinema; roteiro YouTube; gancho; publicitário; página de vendas; argumentativo; emocional; jornalístico; revisão de texto humano; humanização de texto artificial; preservação de gírias; correção pontual; informação insuficiente; premissa incorreta; texto já excelente, preservar integralmente.

Critério de aprovação: objetivo em uma frase, fato conferido, abertura legível no celular, promessa paga, nenhum sinal forte, voz preservada. Um não, corrige e confere de novo.

Executáveis: `python3 -m unittest discover -s super-writing/tests -p 'test_*.py' -v`
Casos editoriais fixos com ID: tests/CASOS.md.
