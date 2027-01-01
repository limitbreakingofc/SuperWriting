# Conferência

Faça passadas separadas: espinha (núcleo, promessa, blocos, destino), fato a fato contra a fonte e escuta pela `spoken-writing` se narrado. Ao editar um trecho, releia trecho e emenda.

## Contrato conferível

Em roteiro longo ou auditoria, marque cada item em uma linha. Escreva o rótulo, o identificador entre colchetes, dois-pontos e o conteúdo. O identificador pode ser omitido quando há um só par da mesma categoria.

- Cada `Promessa` precede o respectivo `Pagamento`.
- Cada `Pergunta aberta` precede o respectivo `Fechamento`.
- Cada `Afirmação` deve incluir `Fonte:` e a origem conferível na mesma linha.

Reutilize o identificador para ligar os itens do par. O verificador `scripts/verificar_estrutura.py` confere os vínculos e a presença das fontes. Na leitura, verifique se as conclusões respeitam os limites da evidência.

## Testes de espinha

- **Molde:** blocos com desenho e peso iguais, ou frase verdadeira trocando o assunto, reprovam.
- **Troca:** se dois blocos trocam de lugar sem quebrar nada, é lista — assuma lista ou ache a espinha.
- **Remoção:** tirou e sentido/impacto ficaram iguais -> sai, mesmo importante para quem viveu (nunca remova fato travado, prova ou atribuição).
- **Pergunta vigente:** bloco sem pergunta ativa nem pagamento é candidato a corte/fusão (sem cota de loop).
- **Recontar:** após uma passagem, quem assistiu reconta o núcleo numa frase ou imagem? Se não, condense e reancore ponto complexo numa comparação simples da fonte.
- **Arco pessoal:** problema vago, busca pulada ou pagamento genérico reprovam — especifique com fatos da fonte ou assuma pagamento sem resolução.

## Conferência

Gate de cinco perguntas respondido, verificador sem erro quando houver marcação e lacunas rotuladas fora do roteiro.
