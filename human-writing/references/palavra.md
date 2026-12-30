# Palavra: depois do inventário, só no livre

Critério: trocar palavra só quando remove característica de IA ou clareia, sem mudar item travado, registro nem referente. Sem ganho nomeável, não troca.

```text
troca válida ⇔ ganho nomeável ∧ sentido igual ∧ referente igual
                 ∧ registro e carga iguais ∧ compreensão igual
```

Escopo: palavra e expressão curta dentro da frase. Ordem e desenho da frase são do ritmo; blocos e layout, do visual.

## 1. Vocabulário da camada

- **Sinal**: característica de IA no livre — palavra genérica, inflada, nominalizada, decalque, falsa agência, frase portátil, metáfora vazia ou voz de assistente.
- **Candidata**: palavra ou expressão proposta para substituir a atual.
- **Ganho**: em uma frase curta, qual sinal saiu ou o que clareou.
- **Referente**: aquilo de que a palavra fala; trocar o nome sugere outra coisa.

## 2. Disparo e extensão

Sinal forte e inequívoco dispara sozinho: anúncio vazio, decalque estranho no idioma, gerúndio avaliativo sem fato, voz de assistente. Sinal fraco (palavra de lista isolada) só dispara com vizinho forte no mesmo trecho. Reconstrua a frase inteira só com sinal em conjunto nela ou pedido explícito.

## 3. Delta do gate nesta camada

Vale o gate global do `SKILL.md`. Nesta camada:
- hedge de certeza ("talvez", "de certa forma") é grau travado, não qualificador vago;
- conotação conta ("desligamento" e "demissão" afirmam o mesmo fato com carga diferente);
- candidata precisa mas rara reprova se existe palavra comum com o mesmo sentido; termo técnico exato fica, mesmo difícil;
- regência, concordância e colocação precisam soar naturais na variedade do autor, sem padronização forçada;
- catálogo de palavra vale só para o idioma dele.

## 4. Problemas de palavra e a correção

Guarda: termo técnico do domínio, termo definido, nome de marca e palavra que carrega avaliação ou voz do autor não são sinal ("robusto" em estatística, "jornada do cliente" como termo definido, "ecossistema" em biologia ficam).

| problema no livre | correção | limite |
|---|---|---|
| palavra genérica sem referente: "ecossistema", "jornada", "cenário" | nomeie a coisa que a fonte nomeia, ou corte a palavra | sem nome na fonte, não invente; corte só se nada se perde |
| verbo inflado: "alavancar", "potencializar", "viabilizar" | verbo exato da ação: aumentar, acelerar, permitir | não pode afirmar fato consumado que a fonte não afirma |
| nominalização com auxiliar vazio: "realizar a otimização de" | verbo da ação: "otimizar" | desfazer não pode inventar ator nem obrigação |
| evitação de cópula: "serve como um testemunho", "ergue-se como" | "é", "tem" ou o verbo exato | se a fórmula afirma função real, ela fica |
| anúncio vazio: "vale ressaltar", "é importante destacar" | corte e diga o ponto direto | se carrega relação, troque pela relação ("além disso" -> "também", só sem ambiguidade de soma); se carrega ênfase do autor, mantenha |
| qualificador vago: "relevante", "adequado", "robusto" sem referente | equivalente no mesmo grau, ou o fato da fonte que sustenta | avaliação do autor não some nem rebaixa; sem equivalente seguro, mantenha |
| decalque do inglês: "endereçar um problema", "no final do dia" | forma natural do idioma, mesmo sentido | termo técnico corrente e marca ficam ("deploy", "commit") |
| rodízio de sinônimo para o mesmo conceito | um termo por conceito no documento inteiro | pronome e retomada natural com antecedente claro ficam |
| substantivo abstrato empilhado | desmonte nomeando a relação entre eles | cadeia que é termo definido fica; não invente causa nem agente |
| gerúndio avaliativo no fim: ", destacando o compromisso robusto" | corte a cauda livre; avaliação do autor fica em frase simples, no mesmo grau | gerúndio com dado ou ação fica: "reduzindo de 480 ms para 190 ms" |
| paralelismo negativo sem adversário real: "não é sobre X, é sobre Y" | diga a relação direto, com o fato que a sustenta | relação é travada: adição não vira insuficiência, prioridade não vira exclusão |
| falsa agência de inanimado: "os dados nos dizem", "a decisão emerge" | nomeie o ator humano ou o fato direto | sem ator na fonte, não invente pessoa ou equipe |
| frase portátil que serve para qualquer empresa/produto: "busca excelência contínua" | corte o vazio ou use só o detalhe concreto já presente na fonte | não invente exemplo, métrica nem prova fora da fonte |
| benefício genérico ou tautologia: "traz efeito de sabão" para um mod chamado Soap; "esse detalhe importa"; "vai sentir a diferença" | teste do nome trocado: troque o assunto por outro qualquer — se a frase continua verdadeira, ela não diz nada deste assunto; corte, ou diga o que muda concretamente segundo a fonte | sem fato concreto na fonte, a frase sai e o item encolhe; item menor ganha menos texto, não uma frase de enchimento para fechar o bloco |
| metáfora genérica no lugar de afirmação: "divisor de águas", "mover o ponteiro" | diga o efeito literal afirmado na fonte | metáfora autoral concreta fica |
| resumo abstrato apagando a cena da fonte: emoção só nomeada ("ficou aliviado"), fala parafraseada formal, pensamento polido como relatório | use o gesto, a fala ou o pensamento que a fonte já traz, na forma dela; nome do lugar basta, inventário de cenário sai | âncora que a fonte não tem não se inventa: sem gesto, fala ou pensamento na fonte, o resumo honesto fica |
| voz de assistente RLHF: "Ótima pergunta", "Espero ter ajudado", "Em suma, fica evidente" | corte a abertura/fecho servil e vá ao ponto | saudação real em e-mail ou carta do autor fica |

## 5. Exemplos no ponto de decisão

Par contrastivo completo:

- **Antes:** "Vale ressaltar que a atualização viabiliza a redução do tempo de resposta, destacando nosso compromisso robusto com a qualidade."
- **Depois:** "A atualização permite reduzir o tempo de resposta."
- **Ganho:** anúncio vazio, verbo inflado e gerúndio avaliativo saíram; a modalidade de "viabiliza" ficou em "permite reduzir", sem afirmar fato consumado nem inventar número para o compromisso.
- **Não mexer:** "estimador robusto na presença de extremos" fica igual ("robusto" é termo estatístico exato). Em "O modelo mostrou robustez diante de outliers, mantendo a precisão mesmo com dados ausentes.", não troque "robustez" nem "outliers" por sinônimo genérico; ajuste no máximo a fluidez ao redor.

Segundo par, travado na forma com teto e condição:

- **Antes:** "É importante ressaltar que, segundo o relatório oficial, até 15% dos usuários podem ter acesso antecipado ao recurso em https://app.exemplo.com/beta, o que demonstra nosso compromisso inabalável com a inovação."
- **Depois:** "Segundo o relatório oficial, até 15% dos usuários podem ter acesso antecipado ao recurso em https://app.exemplo.com/beta."
- **Ganho:** anúncio vazio e cauda elogiosa sem referente saíram; atribuição ("relatório oficial"), "até 15%", "podem", "acesso antecipado" e a URL literal ficaram intactos.

| fonte | troca | decisão | por quê |
|---|---|---|---|
| "a solução alavanca resultados no ecossistema digital" | "a solução aumenta vendas nas lojas on-line" | só se a fonte afirma vendas e lojas | sem fonte, são fato novo; corte o vazio e entregue o sustentado |
| "a revisão viabilizou a contratação" | "a revisão permitiu contratar" | aprova | "permitiu" mantém condição; "contratamos" afirmaria fato consumado |
| "foi um marco para a empresa" | "foi um passo para a empresa" | reprova | rebaixa a avaliação do autor |
| "o relatório foi publicado ontem" | "publicaram o relatório ontem" | reprova sem ator na fonte | voz ativa inventaria ator; passiva com ator desconhecido está certa |
| "além disso, o custo caiu" | "o custo também caiu" | aprova | soma é relação travada; a palavra troca, a relação fica |
| "os dados revelam uma oportunidade única de excelência" | "os dados mostram..." (com o dado da fonte) ou corte se sem referente | aprova | remove falsa agência e frase portátil sem inventar prova |

## 6. Limites da camada

1. Troca que muda item travado se desfaz, mesmo com frase mais bonita.
2. Precisão sem fonte é fato novo.
3. Mesmo conceito, mesmo termo, quando o referente precisa ser nomeado.
4. Sinônimo raro por raridade, gíria forçada, erro plantado e variação para parecer humano são proibidos.

## 7. Conferência final

- [ ] toda troca tem ganho nomeável e passou no gate
- [ ] nenhum fato novo entrou pela palavra mais específica
- [ ] mesmo conceito com o mesmo termo no documento inteiro
- [ ] registro, voz do autor e termo técnico preservados
- [ ] texto já limpo voltou igual
