# Palavra: depois do inventário, só no livre

Troque palavra só para remover traço de IA ou clarear, sem mudar travado, registro nem referente. Sem ganho nomeável, não troca.

```text
troca válida ⇔ ganho nomeável ∧ sentido igual ∧ referente igual ∧ registro e carga iguais ∧ compreensão igual
```

Escopo: palavra e expressão curta na frase (ordem é ritmo; layout é visual).

## 1. Disparo e delta do gate

Sinal forte dispara sozinho (anúncio vazio, decalque estranho, gerúndio avaliativo vazio, voz de assistente, falsa naturalidade). Palavra de lista isolada só dispara com vizinho forte. Só reconstrua a frase inteira com sinais em conjunto ou pedido explícito.

Vale o gate global (`SKILL.md`). Nesta camada:
- hedge de certeza ("talvez", "de certa forma") é grau travado, não vago;
- conotação conta ("desligamento" ≠ "demissão");
- palavra comum vence sinônimo raro; termo técnico exato fica, mesmo difícil;
- respeite regência e variedade do autor; catálogo vale só no idioma dele.

Guarda: termo técnico, termo definido, marca e avaliação/voz do autor ficam ("robusto" em estatística, "ecossistema" em biologia).

## 2. Problemas de palavra e correção

| problema no livre | correção | limite |
|---|---|---|
| genérico sem referente: "ecossistema", "jornada", "cenário" | nomeie o referente da fonte ou corte | sem nome na fonte, não invente |
| verbo inflado: "alavancar", "potencializar", "viabilizar" | verbo exato: aumentar, acelerar, permitir | não afirmar fato consumado sem fonte |
| nominalização vazia: "realizar a otimização de" | verbo da ação: "otimizar" | não inventar ator nem obrigação |
| evitação de cópula: "serve como um testemunho", "ergue-se como" | "é", "tem" ou verbo exato | mantenha se afirmar função real |
| anúncio vazio: "vale ressaltar", "é importante destacar" | corte e diga direto | preserve se carregar relação ou ênfase do autor |
| qualificador vago: "relevante", "adequado", "robusto" solto | equivalente no mesmo grau ou fato da fonte | não rebaixar avaliação do autor |
| decalque do inglês: "endereçar um problema", "no final do dia" | forma natural do idioma, mesmo sentido | termo técnico corrente e marca ficam ("deploy", "commit") |
| rodízio de sinônimos para o mesmo conceito | um termo por conceito no documento | pronome/retomada clara fica |
| substantivos abstratos empilhados | desmonte nomeando a relação | termo definido fica; não inventar causa/agente |
| gerúndio avaliativo vazio: ", destacando o compromisso robusto" | corte a cauda livre; avaliação do autor vai em frase simples | gerúndio com dado/ação fica ("reduzindo de 480 ms para 190 ms") |
| paralelismo negativo sem adversário: "não é sobre X, é sobre Y" | diga a relação direto com o fato | soma não vira insuficiência; prioridade não vira exclusão |
| falsa agência: "os dados nos dizem", "a decisão emerge" | ator humano da fonte ou fato direto | não inventar ator ausente |
| frase portátil ou tautologia: "busca excelência contínua", "esse detalhe importa" | teste do nome trocado: se serve para qualquer assunto, corte ou troque pelo fato concreto da fonte | sem fato na fonte, encolha o trecho sem enchimento |
| metáfora gasta: "divisor de águas", "mover o ponteiro" | efeito literal afirmado na fonte | metáfora autoral concreta fica |
| resumo abstrato apagando cena da fonte | use gesto, fala ou pensamento que a fonte já traz; nome do lugar basta | não inventar âncora ausente na fonte |
| voz de assistente: "Ótima pergunta", "Espero ter ajudado", "Em suma, fica evidente" | corte abertura/fecho servil | saudação real de e-mail/carta do autor fica |
| falsa naturalidade (IA de segunda onda): "Na prática?", "Simples assim.", "A verdade é uma só:", "Olha," plantado | diga direto no registro do autor, sem bordão encenado | preserve se vier da voz do autor na fonte |

## 3. Exemplos no ponto de decisão

Par contrastivo completo:

- **Antes:** "Vale ressaltar que a atualização viabiliza a realização da redução do tempo de resposta no suporte, endereçando um gargalo crítico que os dados nos dizem afetar o atendimento, destacando nosso compromisso robusto com a qualidade."
- **Depois:** "A atualização permite ao suporte reduzir o tempo de resposta e enfrentar um gargalo crítico apontado pelos dados do atendimento."
- **Ganho:** saíram anúncio vazio, verbo inflado, nominalização, decalque ("endereçando"), falsa agência ("os dados nos dizem") e gerúndio avaliativo; "permite" preserva a possibilidade sem afirmar fato consumado nem inventar número.
- **Não mexer:** "estimador robusto na presença de extremos" fica igual ("robusto" é termo estatístico). Em "O modelo mostrou robustez diante de outliers, mantendo a precisão mesmo com dados ausentes.", preserve "robustez" e "outliers".

Segundo par, ensaio com decalques, metáfora vazia e falsa naturalidade:

- **Antes:** "No final do dia, escrever bem não é apenas sobre escolher palavras bonitas; é sobre criar uma conexão genuína com quem lê. Na prática? Simples assim. Quando um texto serve como um testemunho de clareza, ele move o ponteiro da confiança no ecossistema de comunicação."
- **Depois:** "Escrever bem vai além de escolher palavras bonitas: cria conexão real com quem lê. Um texto claro aumenta a confiança do leitor."
- **Ganho:** saíram decalques ("no final do dia", "é sobre"), falsa naturalidade ("Na prática? Simples assim."), evitação de cópula, metáfora gasta e genérico ("ecossistema de comunicação"); "além de" preservou a soma sem virar insuficiência.

Terceiro par, travado na forma com teto e possibilidade:

- **Antes:** "É importante ressaltar que, segundo o relatório oficial, até 15% dos usuários podem ter acesso antecipado ao recurso em https://app.exemplo.com/beta, o que demonstra nosso compromisso inabalável com a inovação."
- **Depois:** "Segundo o relatório oficial, até 15% dos usuários podem ter acesso antecipado ao recurso em https://app.exemplo.com/beta."
- **Ganho:** anúncio vazio e cauda elogiosa saíram; atribuição, "até 15%", "podem" e URL literal intactos.

| fonte | troca | decisão | por quê |
|---|---|---|---|
| "a solução alavanca resultados no ecossistema digital" | "a solução aumenta vendas nas lojas on-line" | só com fonte | sem fonte, vendas/lojas são fato novo |
| "a revisão viabilizou a contratação" | "a revisão permitiu contratar" | aprova | mantém condição; "contratamos" afirmaria fato consumado |
| "foi um marco para a empresa" | "foi um passo para a empresa" | reprova | rebaixa avaliação do autor |
| "o relatório foi publicado ontem" | "publicaram o relatório ontem" | reprova sem ator | voz ativa inventaria ator |
| "além disso, o custo caiu" | "o custo também caiu" | aprova | preserva relação de soma |

## 4. Conferência

Troca que altera travado ou cria fato novo se desfaz. Proibido sinônimo raro por raridade, gíria forçada, erro plantado e variação artificial. Confira: ganho nomeável em cada troca, termo único por conceito, registro/voz/termos técnicos preservados e texto limpo igual.
