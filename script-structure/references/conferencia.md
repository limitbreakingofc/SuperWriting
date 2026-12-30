# Conferência

Passadas separadas, nunca de memória: espinha (núcleo, promessa, blocos, destino), fato a fato contra a fonte e escuta pela `spoken-writing` quando for narrado. Ao mexer num trecho, releia o trecho e a emenda.

## Contrato conferível

Em roteiro longo ou auditoria, etiquete no esqueleto: `Promessa [P1]: ...`, `Pagamento [P1]: ...`, `Pergunta aberta [Q1]: ...`, `Fechamento [Q1]: ...` e `Afirmação [A1]: fato. Fonte: origem conferível`. Promessa sem pagamento, pergunta sem fechamento e afirmação sem fonte reprovam em `scripts/verificar_estrutura.py`. Se houver só um par de cada tipo, os identificadores são opcionais. Uma abertura precisa preceder a resposta. Cada marcação ocupa uma linha e o arquivo sem marcação continua válido.

Exemplo fictício para rodar com o verificador.

```text
Promessa [P1]: medir quanto a lanterna dura no modo econômico.
Pergunta aberta [Q1]: quando a luz apagou?
Afirmação [A1]: a luz apagou após três horas. Fonte: registro do teste no modo econômico.
Fechamento [Q1]: ao fim da terceira hora.
Pagamento [P1]: mostrar o ajuste e a duração medida.
```

O código confere os vínculos. A leitura precisa barrar extrapolações como “dura três horas em qualquer modo”.

Teste do molde: blocos com mesmo desenho e peso igual, ou frase verdadeira trocando o assunto, reprovam mesmo com cada bloco claro. Teste da troca: se dois blocos trocam de lugar sem quebrar nada, é lista; assuma lista ou ache a espinha. Teste da remoção: tire o detalhe, personagem ou trecho em dúvida; se sentido e impacto ficam iguais, ele sai, mesmo sendo importante para quem viveu — importância pessoal não é função na peça. Verdade, respiração e prova continuam função; remoção que apaga fato travado ou atribuição reprova. Pergunta vigente: em cada bloco, saiba dizer o que quem assiste se pergunta agora; bloco sem pergunta e sem pagamento é candidato a corte ou fusão, sem virar cota de loop. Teste do recontar: depois de uma passagem, quem assistiu consegue recontar o núcleo a outra pessoa numa frase ou imagem só? Se precisa do roteiro inteiro para explicar, o núcleo ainda não condensou — corte enfeite e nomeie a unidade que viaja. Ponto complexo pode ser dito e depois reancorado numa comparação simples da fonte; repetir a mesma frase com outras palavras não condensa, só alonga. Diagnóstico do arco pessoal: problema vago ("eu sofri") sem fato específico, busca pulada entre antes e depois, ou pagamento genérico ("deu tudo certo") reprovam — especifique com fato da fonte, mostre o método do meio ou assuma o pagamento honesto sem resolução.

## Par contrário

Lista honesta de novidades independentes não precisa fingir espinha: ordem por importância declarada e peso desigual resolvem sem ciclo inventado.

## Conferência

Gate de cinco perguntas respondido, verificador sem erro quando houver marcação e lacunas fora do roteiro, rotuladas.
