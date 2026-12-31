# Conferência

Faça passadas separadas: espinha (núcleo, promessa, blocos, destino), fato a fato contra a fonte e escuta pela `spoken-writing` se narrado. Ao editar um trecho, releia trecho e emenda.

## Contrato conferível

Em roteiro longo ou auditoria, etiquete no esqueleto (uma marcação por linha; IDs opcionais se houver só um par; abertura antes da resposta): `Promessa [P1]: ...`, `Pagamento [P1]: ...`, `Pergunta aberta [Q1]: ...`, `Fechamento [Q1]: ...` e `Afirmação [A1]: fato. Fonte: origem conferível`. Promessa sem pagamento, pergunta sem fechamento e afirmação sem fonte reprovam em `scripts/verificar_estrutura.py`.

```text
Promessa [P1]: mostrar por que o gasto em nuvem dobrou em março sem aumento de tráfego.
Pergunta aberta [Q1]: qual serviço puxou a alta da fatura?
Afirmação [A1]: consultas sem índice responderam por 64% do custo adicional. Fonte: fatura de abril e log do banco.
Fechamento [Q1]: o gargalo estava nas consultas sem índice do relatório diário.
Pagamento [P1]: exibir a fatura por serviço e a consulta que gerou a cobrança.
```

O código checa vínculos; a leitura barra extrapolações (como "todo banco sem índice dobra a fatura").

## Testes de espinha

- **Molde:** blocos com desenho e peso iguais, ou frase verdadeira trocando o assunto, reprovam.
- **Troca:** se dois blocos trocam de lugar sem quebrar nada, é lista — assuma lista ou ache a espinha.
- **Remoção:** tirou e sentido/impacto ficaram iguais -> sai, mesmo importante para quem viveu (nunca remova fato travado, prova ou atribuição).
- **Pergunta vigente:** bloco sem pergunta ativa nem pagamento é candidato a corte/fusão (sem cota de loop).
- **Recontar:** após uma passagem, quem assistiu reconta o núcleo numa frase ou imagem? Se não, condense e reancore ponto complexo numa comparação simples da fonte.
- **Arco pessoal:** problema vago, busca pulada ou pagamento genérico reprovam — especifique com fatos da fonte ou assuma pagamento sem resolução.

## Par contrário

Lista honesta de novidades independentes não finge espinha: ordem por importância e peso desigual resolvem.

## Conferência

Gate de cinco perguntas respondido, verificador sem erro quando houver marcação e lacunas rotuladas fora do roteiro.
