# Inventário: primeiro, o que não pode mudar


Antes de trocar uma palavra, faça o inventário. Ele separa o que está **travado** do que está **livre**. Humanize só o livre — reconstruindo a forma quando preciso, sem tocar no travado.

```text
invariante: sentido(travado na saída) = sentido(travado na fonte)
            forma literal idêntica  ∧  fato novo = ∅
```

O inventário é interno: não entra na entrega, salvo pedido. O modo vem do roteador (`SKILL.md`): curto e padrão trabalham mentalmente, só com travados e dependências; auditoria escreve o registro em JSON. Texto gerado na hora a partir de fatos dados usa como fonte esses fatos e o pedido: não crie item para o que não foi dado. Diagnosticar não reescreve. Texto já limpo volta igual.

## 1. As palavras desta regra

- **Fonte** é o texto original. No texto do zero, fonte é o conjunto de fatos dados.
- **Pedido** é a instrução de quem encomendou: escopo, tamanho, formato, trecho que não se mexe. Restrição do pedido também trava.
- **Item** é a menor informação que pode mudar o sentido — um dado, uma afirmação, uma relação entre trechos. Nem palavra por palavra, nem parágrafo inteiro de uma vez.
- **Travado** é o item cujo sentido não pode mudar. A forma pode mudar, se o sentido ficar igual.
- **Travado na forma** é o item que não pode mudar nem de palavra: citação literal, nome e grafia, termo definido, código, link, placeholder e formato estrito.
- **Livre** é a forma de contar que não carrega sentido, voz nem ênfase.
- **Fato novo** é afirmação factual sem fonte e sem pedido. Conectivo e organização não são fato novo, desde que não afirmem relação que a fonte não afirma.


## 2. Ordem de trabalho

1. Leia a fonte inteira e o pedido.
2. Liste os itens, incluindo a ligação entre eles quando mudar a ordem quebraria referência, condição ou causa.
3. Marque cada item pelo teste da seção 3.
4. Se faltar fato central ou houver contradição, resolva pela seção 5 antes de escrever.
5. Humanize só o livre. Item travado pode trocar de palavra equivalente e de lugar dentro da mesma relação; reordenar as ideias não é desta skill e ordem de revelação do autor é travada. Não pode mudar de sentido.
6. Confira pela seção 7 antes de entregar.

Só o modo auditoria escreve registro, e ele usa schema fechado: estado que passa de peça em peça, sem campo inventado. Nos modos curto e padrão, os mesmos campos guiam o julgamento sem formulário.

```json
[
  {"item": "atribuição, teto e possibilidade", "marca": "travado",
   "literal": null, "referente": "pessoas afetadas",
   "relacao": "atribui à prefeitura", "restricao": null},
  {"item": "endereço do formulário", "marca": "travado na forma",
   "literal": "https://exemplo.com/formulario", "referente": "formulário",
   "relacao": null, "restricao": null},
  {"item": "elogio final sem referente", "marca": "livre",
   "literal": null, "referente": null, "relacao": null, "restricao": null}
]
```

Regras do schema (modo auditoria): todo item tem exatamente os seis campos `item`, `marca`, `literal`, `referente`, `relacao` e `restricao`; `marca` é só `travado`, `travado na forma` ou `livre`; `literal` é o trecho exato, caractere a caractere, só em `travado na forma`, e `null` nos outros; `referente`, `relacao` e `restricao` são texto curto ou `null`. Campo fora do schema, marca nova ou `literal` em item livre reprova o registro: corrija o inventário antes de humanizar, não durante.

## 3. O teste da marca

Para cada item, pergunte: **se eu mudar isto, muda alguma destas coisas?**

- quem fala, quem afirma ou a quem o texto atribui a afirmação;
- o quê, quanto, quando ou onde;
- condição, exceção ou ordem obrigatória dos passos;
- certeza ou obrigação: `pode`, `deve`, `é vedado`, `talvez`, `até`, `quase`, `sempre`, `nunca`;
- negação ou quantificador: `todos`, `alguns`, `nenhum`, e o alcance deles;
- avaliação, importância ou conclusão do autor;
- relação entre ideias: soma, prioridade, exclusão, insuficiência, causa, contraste;
- o objetivo da pergunta: o que ela quer saber e o que ela pressupõe;
- a voz do autor ou o registro do gênero.

Um "sim" marca **travado**. Nenhum "sim" marca **livre**. Não saber responder marca **travado**.

Avaliação do autor é travada quando é a afirmação principal sobre coisa nomeada, com grau: "foi um marco", "a reunião foi produtiva". Elogio é livre quando é cauda sem referente que só enfeita afirmação já completa: ", destacando seu compromisso robusto". Teste: apagar perde um juízo que o leitor usaria para decidir? Perde, travado no grau; não perde, livre. Na dúvida, travado.

Categoria não decide a marca. Ordem, transição, ritmo, abertura, fechamento e repetição só são livres quando não carregam sentido, voz nem ênfase: "mas" e "portanto" carregam relação, condição antes da ação carrega obrigação, repetição pode ser a ênfase do autor. Voz do autor e registro do gênero são travados; maneirismo de IA não é voz do autor — é o alvo da humanização. Sem amostra do autor, não invente voz.

## 4. Exemplos no ponto de decisão

| fonte | item | marca | por quê |
|---|---|---|---|
| "foi um marco para a empresa" | a importância dada pelo autor | travado | a palavra pode trocar por equivalente no mesmo grau; "passo" rebaixa a avaliação e reprova |
| "não só vendeu mais, também fidelizou" | relação de soma | travado | virar "vender não basta" troca a tese para insuficiência |
| "segundo a prefeitura, até 300 pessoas podem ter sido afetadas" | atribuição, `até` e `podem` | travado | sem eles, possibilidade atribuída vira fato confirmado |
| "a clínica passou a fechar às 21h, destacando seu compromisso robusto" | o elogio final | livre | não acrescenta informação; o dado travado é o horário |
| "atualizou o servidor, reduzindo a resposta de 480 ms para 190 ms" | o gerúndio final | travado | carrega dado mensurável; apagar perde fato |

| "É vedado o compartilhamento de credenciais. O acesso será revogado imediatamente em caso de descumprimento." | obrigação e consequência | travado | manter igual: suavizar o tom enfraquece a obrigação e abre margem para disputa |
| "A entrega sai amanhã, mas o prazo oficial continua indefinido." | os dois prazos afirmados | travado | contradição da fonte: não escolher uma versão; ressalva fora do corpo principal |

## 5. Quando falta, contradiz ou não dá para saber

- **Falta fato central**, sem o qual o texto não existe, e a operação exige completar: pergunte, se a resposta muda o centro do texto; se não der para perguntar, inclusive quando o pedido exige entrega imediata, entregue só o sustentado e declare a lacuna fora do texto, separada e rotulada, depois dele. Humanizar a forma não para por lacuna que já estava na fonte — ela continua lacuna, não vira invenção.
- **Fonte contraditória ou ambígua** em ponto que muda o sentido: não escolha em silêncio. Pergunte ou declare a ambiguidade fora do texto. Ambiguidade intencional — humor, suspense, poesia — é travada: não resolva o que o autor deixou aberto.
- **Erro óbvio de digitação** que não muda o sentido: corrija. Se a correção pode mudar o sentido, trate como ambiguidade.

Nunca invente número, caso, experiência do autor ou intimidade com o leitor para preencher o livre. Inventado é fato novo, e fato novo reprova.

## 6. Limites da camada

1. Item travado não some, não enfraquece, não fortalece e não muda de sentido — nem com frase mais bonita. Troca que muda item travado se desfaz.
2. Item travado na forma fica literal, caractere a caractere.
3. Na dúvida entre travado e livre, travado. Na dúvida entre parar e inventar, parar.
4. O inventário não prova que o texto ficou humano. Ele só garante que humanizar não trocou o que o texto diz.

## 7. Conferência final

Compare a saída com o inventário, não com a sua intenção:

- [ ] nome, número, data, unidade e link iguais aos da fonte, conferidos um a um
- [ ] atribuição, afirmação e negação iguais, com o mesmo alcance
- [ ] certeza, obrigação, condição e exceção iguais
- [ ] avaliação, conclusão, relação e objetivo iguais
- [ ] voz do autor e registro do gênero preservados; maneirismo de IA removido
- [ ] nenhum fato novo entrou pelo livre

Havendo Python 3 e item travado na forma, a conferência mecânica é do verificador: `scripts/verificar_travados.py fonte saida --inventario inv.json` confere URL, e-mail, placeholder, código, citação, número e cada `literal` do inventário, e valida o schema. Ele não confere sentido, atribuição nem grau: isso é a lista acima. Sem script, confira os mesmos itens um a um.

Falhou um item: corrija o trecho e as dependências dele, e confira de novo. Se não der para corrigir sem mudar item travado, pare e declare o conflito fora do texto. Não entregue com item travado alterado em silêncio.
