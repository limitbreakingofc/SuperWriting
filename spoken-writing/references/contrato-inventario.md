# Contrato de escuta e inventário falado

Antes de trocar uma palavra: contrato diz para quem o texto soa; inventário separa **travado** de **livre** e marca **risco sonoro**. Prepare para o ouvido só o livre.

```text
invariante: sentido(travado na saída) = sentido(travado no texto revisado)
            forma literal idêntica  ∧  fato novo = ∅
            risco sonoro resolvido ou declarado fora do texto
```

Contrato e inventário são internos, salvo pedido ou modo auditoria. Modo vem do roteador: curto e padrão, mental; auditoria, JSON. Diagnosticar não reescreve. Texto já falável volta igual.

## 1. Palavras desta regra

- **Texto revisado**: fonte criada/revisada pela escrita em geral e, quando o destino pede, humanizada pela human-writing. Esta parte trabalha em cima dele, não o refaz.
- **Pedido**: destino, duração, motor, trecho intocável. Restrição do pedido também trava.
- **Contrato de escuta**: decisões do destino que mudam o texto falado. Sem ele, a mesma frase acerta num destino e erra noutro.
- **Item**: menor informação que pode mudar o sentido — dado, afirmação, relação entre trechos.
- **Travado**: sentido não muda; palavra pode trocar por equivalente no mesmo grau.
- **Travado na forma**: não muda nem de palavra — citação literal, nome e grafia, termo definido, código, formato estrito.
- **Livre**: forma de contar sem sentido, voz nem ênfase.
- **Risco sonoro**: o que a página resolve e o ouvido não — número e unidade, data e hora, nome difícil, sigla, termo estrangeiro, homófono, símbolo, link, referência visual. Não é quarta marca: é coluna sobre item travado ou livre.
- **Fato novo**: afirmação factual sem fonte e sem pedido. Conectivo e organização não são fato novo, se não afirmarem relação que a fonte não afirma.

## 2. Contrato: para quem soa

Preencha só o que o pedido dá ou o destino implica. Faltou algo que muda o centro: pergunte. No resto, padrão declarado — uma escuta, sem tela, sem duração fechada, registro do autor — declarado fora do texto quando decidir alguma troca. Campo que não muda decisão nenhuma não se pergunta nem se declara.

| campo | decide |
|---|---|
| quem ouve | vocabulário e contexto antes do detalhe; familiaridade com o assunto, idade, segunda língua, ruído, legenda e atenção dividida — dirigindo, andando, fazendo outra coisa — mudam densidade, repetição, pausa e reancoragem — sem presumir déficit nem simplificar fato |
| uma vez ou pode voltar | repetição de referente, sinal de virada, número que precisa pousar |
| tela ou só áudio | referência visual fica, vira instrução ouvível ou sai |
| duração | cortar palavra, nunca acelerar a voz; estimativa é faixa, nunca promessa |
| humano, TTS ou os dois | no TTS, pontuação e palavra carregam tudo; no humano, a página ajuda |
| registro e voz do autor | contração e palavra comum onde o registro permite, sem gíria inventada |
| motor nomeado | só registra aqui; marcação é do adaptador, no fim |

Diagnóstico e ajuste pontual usam contrato curto: destino e tela bastam.

## 3. Ordem de trabalho

1. Leia texto revisado e pedido inteiros.
2. Feche o contrato: pedido, destino, padrão declarado no resto.
3. Liste os itens e as ligações cuja quebra mudaria referência, condição ou causa.
4. Marque cada item (§4) e aponte seu risco sonoro.
5. Fato central faltando, contradição ou risco sem resolução segura: resolva pela §6 antes de escrever.
6. Prepare só o livre. Travado pode trocar de palavra equivalente e de lugar dentro da mesma relação; reordenar ideias e ordem de revelação do autor não são desta parte.
7. Confira pela §7.

Só auditoria escreve registro, em schema fechado: os seis campos da irmã mais `risco_sonoro`, porque o texto chega revisado por ela. Curto e padrão usam os mesmos campos como julgamento, sem formulário.

```json
[
  {"item": "horário de fechamento", "marca": "travado", "literal": null,
   "referente": "a clínica", "relacao": null, "restricao": null,
   "risco_sonoro": "hora em dígito: forma falada sem mudar precisão"},
  {"item": "instrução do link", "marca": "livre", "literal": null,
   "referente": "o formulário", "relacao": null, "restricao": "só áudio, sem tela",
   "risco_sonoro": "referência visual: 'abaixo' não se ouve"},
  {"item": "nome da agência", "marca": "travado na forma", "literal": "NASA",
   "referente": "a agência espacial", "relacao": null, "restricao": null,
   "risco_sonoro": null}
]
```

Schema: exatamente os sete campos; `marca` só `travado`, `travado na forma` ou `livre`; `literal` é o trecho exato, só em `travado na forma`, `null` nos outros; demais campos, texto curto ou `null`. Campo fora do schema, marca nova ou `literal` em item livre reprova o registro — corrija o inventário antes de preparar o texto.

## 4. Teste da marca e pergunta do ouvido

Para cada item: **se eu mudar isto, muda alguma destas coisas?**

- quem fala, quem afirma, a quem se atribui;
- o quê, quanto, quando, onde;
- condição, exceção, ordem obrigatória;
- certeza ou obrigação: `pode`, `deve`, `é vedado`, `talvez`, `até`, `quase`, `sempre`, `nunca`;
- negação ou quantificador e seu alcance: `todos`, `alguns`, `nenhum`;
- avaliação, importância, conclusão do autor;
- relação entre ideias: soma, prioridade, exclusão, insuficiência, causa, contraste;
- objetivo da pergunta: o que quer saber, o que pressupõe;
- voz do autor, registro do gênero.

Um "sim": **travado**. Nenhum: **livre**. Não sabe: **travado**.

Depois, a pergunta desta parte: **ouvido uma vez, sem ver, entende-se e pronuncia-se sem ambiguidade?** Não: risco sonoro, nomeado — número, nome, sigla, homófono, símbolo, link, referência visual. Não sabe: trate como risco e declare fora do texto.

Categoria não decide marca. Ordem, transição, ritmo, abertura, fechamento e repetição só são livres sem sentido, voz nem ênfase: "mas" e "portanto" carregam relação; repetição de referente pode orientar quem ouve; pausa pode ser a ênfase do autor. Voz e registro são travados; frase de página que soa lida não é voz — é o alvo. Sem amostra, não invente voz.

## 5. Exemplos no ponto de decisão

| texto revisado | item | marca e risco | por quê |
|---|---|---|---|
| "a clínica passou a fechar às 21h" | horário | travado + risco | valor igual; "nove da noite" só sem mudar precisão nem registro |
| "clique no link abaixo" (só áudio) | referência visual | livre + risco | sem tela, vira instrução ouvível ou sai declarada; com tela, fica |
| "a NASA confirmou" | sigla conhecida | travado na forma, sem risco | escreve normal; expandir piora em motor multilíngue moderno |
| "foram 1.250 inscritos" | número | travado + risco | por extenso, mesmo valor: "mil duzentos e cinquenta inscritos" |
| "segundo a prefeitura, até 300 pessoas podem ter sido afetadas" | atribuição, `até`, `podem` | travado | sem eles, possibilidade atribuída vira fato; ouvido uma vez não volta |
| texto já falável, ritmo bom | tudo | — | volta igual; mexer sem ganho ouvido reprova no gate |

Par contrário: número decisivo nunca arredonda por economia ("cerca de mil" por 1.250 reprova; fato travado vence economia). Atribuição nunca some para encurtar. Nome difícil sem pronúncia confirmada não ganha grafia inventada: declare o risco fora do texto; respelling é hipótese da peça de palavra falável, testada na voz.

## 6. Limites da camada

1. **Não re-humaniza.** Característica de IA que sobrou volta para a human-writing.
2. **Não cria nem reordena.** Gancho, retenção e ordem de revelação são do autor e da peça de vídeo.
3. **Não inventa** pronúncia, gíria, hesitação nem intimidade.
4. **Na dúvida, travado; entre parar e inventar, parar.** Fato faltando, contradição ou risco sem resolução segura voltam sem mexer no ponto, ressalva fora do corpo.
5. **Contrato e inventário não provam leitura humana.** Garantem só que o sentido não trocou; leitura se prova na escuta e, ao gerar, na prova.

## 7. Conferência

- [ ] contrato só com pedido e destino; padrão declarado onde faltou
- [ ] travados iguais ao texto revisado, um a um: número, negação, condição, grau
- [ ] todo risco sonoro listado; nenhum resolvido mudando valor, precisão ou unidade
- [ ] referência visual só com tela no contrato
- [ ] nenhum fato, gíria, hesitação ou intimidade inventados
- [ ] texto já falável voltou igual
