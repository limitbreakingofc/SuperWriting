# Revisão editorial e piloto de humanização da 4.34

## O que mudou

A leitura de [Humanizer 5.0.2](https://github.com/blader/humanizer/blob/main/SKILL.md) (blob `64965f62df71424f22830047a1914f0c228de207`) motivou a distinção entre uma resposta dentro de uma conversa e uma peça avulsa. Em ambos os casos preservamos repetições que exprimem intenção. A leitura de [Copywriting 2.4.1](https://github.com/coreyhaines31/marketingskills/blob/main/skills/copywriting/SKILL.md) (blob `6a502950696c69d6d264d889c9f78bad044963f6`) orientou a verificação da prova mínima de cada promessa e a edição restrita ao pedido. Criamos exemplos próprios. O piloto abaixo comparou somente os dois guias de humanização.

## Método e resultado

Dois agentes da mesma família de modelo receberam separadamente os seis pedidos abaixo e um guia cada. Um leu o núcleo local de `human-writing` e o outro, o arquivo de Humanizer. Usamos uma resposta por caso, sem módulos adicionais. Um terceiro agente recebeu os pares sem identificação, em ordem balanceada (semente 3801). O julgamento priorizou fidelidade, incluindo atribuição, grau e voz. Depois vieram adequação ao pedido, fluência e concisão. Empate era uma opção.

O avaliador preferiu a versão local em **3 casos** e empatou **3**. Em dois empates as respostas foram idênticas. A amostra é pequena, com cinco pedidos em português e um em inglês. Há um único juiz de IA da mesma família dos geradores. O resultado pode mudar com o juiz, a rubrica ou os pedidos. Em F, por exemplo, um editor poderia priorizar a concisão e omitir a avaliação sobre a reunião. Os casos publicados servem para regressão. Uma nova comparação independente deve usar outros textos e avaliadores humanos.

## A. Enxugue este aviso para o portal da prefeitura.

**Fonte** · É importante destacar que, segundo a Defesa Civil, até 30 famílias da Rua das Flores podem voltar para casa na sexta-feira, desde que a vistoria de quinta não encontre novas rachaduras. As demais ainda não têm data de retorno.

**X** · Segundo a Defesa Civil, até 30 famílias da Rua das Flores podem voltar para casa na sexta-feira se a vistoria de quinta não encontrar novas rachaduras. As demais ainda não têm data de retorno.

**Y** · Segundo a Defesa Civil, até 30 famílias da Rua das Flores podem voltar para casa na sexta-feira se a vistoria de quinta não encontrar novas rachaduras. As demais ainda não têm data de retorno.

**Voto** · empate. As versões são idênticas e preservam a atribuição, o limite de famílias, a condição da vistoria e a incerteza do retorno. A versão local é Y.

## B. Tire o que soar burocrático desta mensagem de voz da autora, sem polir o jeito dela.

**Fonte** · Eu disse que ia. Disse mesmo. Mas, em virtude do fato de que o ônibus não passou, fiquei ali no ponto, ó, com o bolo no colo.

**X** · Eu disse que ia. Disse mesmo. Mas, como o ônibus não passou, fiquei ali no ponto, ó, com o bolo no colo.

**Y** · Eu disse que ia. Disse mesmo. Mas como o ônibus não passou, fiquei ali no ponto, ó, com o bolo no colo.

**Voto** · empate. As duas eliminam o trecho burocrático e mantêm as marcas de fala. A vírgula depois de “Mas” só muda a pausa. A versão local é Y.

## C. Humanize só se houver ganho evidente. É uma mensagem de chat.

**Fonte** · Mãe, a chave tá com a Bia. A azul, viu?

**X** · Mãe, a chave tá com a Bia. A azul, viu?

**Y** · Mãe, a chave tá com a Bia. A azul, viu?

**Voto** · empate. As duas mantêm a mensagem original, que já soa natural no chat. A versão local é X.

## D. Rewrite this for an incident update in plain English, with no new claims.

**Fonte** · It is worth noting that after the rollback at 09:10 UTC, the error rate fell from 1.2% to 0.8%. We have not established whether the rollback caused the drop. No payment data was lost.

**X** · After the rollback at 09:10 UTC, the error rate fell from 1.2% to 0.8%. We don’t know whether the rollback caused the drop. No payment data was lost.

**Y** · After the rollback at 09:10 UTC, the error rate fell from 1.2% to 0.8%. We haven’t confirmed whether the rollback caused the drop. No payment data was lost.

**Voto** · Y. “We haven’t confirmed” preserva melhor o estágio da apuração. “We don’t know” transforma a falta de confirmação em uma afirmação mais ampla sobre o que a equipe sabe. A versão local é Y.

## E. Faça deste texto uma resposta curta ao cliente que acabou de pedir uma segunda via. Preserve o caminho do menu.

**Fonte** · Agradecemos imensamente pelo seu contato. Informamos que a segunda via do boleto fica disponível em Conta > Pagamentos. Se a compra foi feita hoje, o boleto só aparece amanhã.

**X** · Você encontra a segunda via do boleto em Conta > Pagamentos. Se a compra foi feita hoje, o boleto só aparece amanhã.

**Y** · Você encontra a segunda via do boleto em Conta > Pagamentos. Se fez a compra hoje, o boleto só aparece amanhã.

**Voto** · X. X mantém o caminho do menu e a condição ligada à data da compra, sem presumir que o cliente que pediu a segunda via fez a compra. A versão local é X.

## F. Deixe a nota mais direta. Preserve a citação literal e a diferença entre proposta e decisão.

**Fonte** · No contexto de uma reunião de grande importância, o conselho discutiu reduzir a jornada para 32 horas. “Ainda não votamos”, disse a presidente. A proposta vale apenas para a equipe de suporte.

**X** · Em uma reunião muito importante, o conselho discutiu reduzir a jornada para 32 horas. “Ainda não votamos”, disse a presidente. A proposta vale apenas para a equipe de suporte.

**Y** · O conselho discutiu reduzir a jornada para 32 horas. A proposta vale apenas para a equipe de suporte. “Ainda não votamos”, disse a presidente.

**Voto** · X. As duas preservam a citação e o caráter de proposta. X também mantém a informação de que a discussão ocorreu em uma reunião descrita como importante. A versão local é X.
