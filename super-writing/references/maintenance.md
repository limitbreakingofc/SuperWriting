# Como revisar o conjunto de skills

Use ao modificar o projeto. Edite a regra na pasta responsável. Para scripts compartilhados, altere o arquivo de origem. Mantenha o grafo de cada skill em sua própria pasta. Sem permissão de escrita, forneça proposta e teste.

## Parta de uma falha observável

Localize o primeiro ponto em que a saída deixou de atender ao pedido. Registre a causa, o impacto, a menor mudança possível e como revertê-la. Separe preferência de falha recorrente. Mantenha os casos de teste fora das instruções e da instalação.

Ao mudar descrição, núcleo ou rota, examine com um modelo novo ao menos três pedidos da área e três pedidos vizinhos por skill. Percorra o núcleo isolado e verifique entre três e cinco casos difíceis. Registre falhas de seleção em `tests/triggers.json`. Proteja textos que já funcionam, voz, fatos, citações, segurança, formato e revisão final.

## Teste o projeto e o pacote

Na raiz do clone, rode `python3 super-writing/scripts/ci_check.py --ci --with-sibling --strict-version` para conferir grafos, versões, testes e arquivos. A opção `--check-external-links` exige rede. Use `tools/empacotar.py` com `--validar` para testar o ZIP extraído. Documente a alteração e os limites do teste no histórico.

## Meça o que mudou

Separe verificações automáticas da avaliação por leitores. Para medir compreensão, peça uma decisão após leitura rápida ou um relato depois de uma escuta. Em roteiro, verifique se a pessoa sabe o que mudou e qual prova sustentou cada descoberta. Compare versões sem revelar sua origem aos avaliadores.

O avaliador de `tests/run_evals.py` é configurado fora do projeto. Em `tests/ablacao.py`, exija que o limite inferior do intervalo de 95% por reamostragem fique acima de -0,02 nos grupos de desenvolvimento e reserva. Reavalie os grupos expirados ao trocar de modelo. Confira custo por caso aprovado em `tests/benchmark.py`. Nunca suprima garantias protegidas em busca de economia.

O registro de uso de `scripts/travessia.py` fica desligado por padrão. Com autorização, registre apenas os campos permitidos, fora da skill e sem conteúdo do usuário. Use `resumo` ou `exportar` para a análise local.
