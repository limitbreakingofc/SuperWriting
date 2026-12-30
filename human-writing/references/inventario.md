# Inventário: primeiro, o que não pode mudar

Antes de trocar uma palavra, separe o que está **travado** do que está **livre**. Humanize só o livre.

```text
invariante: sentido(travado na saída) = sentido(travado na fonte)
            forma literal idêntica  ∧  fato novo = ∅
```

O inventário é interno, salvo pedido ou modo `auditoria` (`SKILL.md`). Texto gerado na hora a partir de fatos dados usa como fonte esses fatos e o pedido.

## 1. Definições

- **Fonte**: texto original (ou fatos dados, quando não há rascunho prévio).
- **Pedido**: escopo, tamanho, formato, destino e trecho intocável; restrição do pedido também trava.
- **Item**: menor informação capaz de mudar o sentido — dado, afirmação ou relação entre trechos.
- **Travado**: sentido não muda; palavra pode trocar por equivalente no mesmo grau.
- **Travado na forma**: não muda nem de palavra — citação literal, nome e grafia, termo definido, código, link, placeholder e formato estrito.
- **Livre**: forma de contar sem sentido, voz nem ênfase.
- **Fato novo**: afirmação factual sem fonte e sem pedido. Conectivo e organização só não são fato novo se não afirmarem relação ausente na fonte.

## 2. Ordem de trabalho e schema

1. Leia fonte e pedido inteiros.
2. Liste os itens e ligações cuja quebra mudaria referência, condição ou causa.
3. Marque cada item pelo teste da seção 3.
4. Trate falta central ou contradição pela seção 5 antes de editar.
5. No handoff para `spoken-writing`: na página, número, hora, moeda e porcentagem entram na conferência literal; ao passar para áudio, viram `travado` + `risco_sonoro` (para sair por extenso com valor exato). Código, placa, telefone e sigla/marca literal seguem `travado na forma`.

Só o modo `auditoria` escreve JSON em schema fechado (nos outros, os mesmos campos guiam o julgamento):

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

Regras do schema: todo item tem exatamente os seis campos `item`, `marca`, `literal`, `referente`, `relacao` e `restricao`; `marca` é só `travado`, `travado na forma` ou `livre`; `literal` é o trecho exato, caractere a caractere, só em `travado na forma`, e `null` nos outros; `referente`, `relacao` e `restricao` são texto curto ou `null`. Campo extra, marca nova ou `literal` em item livre reprova o registro: corrija antes de humanizar.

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

Avaliação do autor é travada quando é afirmação principal sobre coisa nomeada, com grau ("foi um marco", "a reunião foi produtiva"). Elogio é livre quando é cauda sem referente que só enfeita afirmação já completa (", destacando seu compromisso robusto"). Teste: apagar perde juízo usado para decidir? Perde, travado no grau; não perde, livre. Na dúvida, travado.

Categoria não decide a marca: "mas" e "portanto" carregam relação; condição antes da ação carrega obrigação; repetição pode ser ênfase. Voz e registro são travados; maneirismo de IA não é voz do autor.

## 4. Exemplos no ponto de decisão

| fonte | item | marca | por quê |
|---|---|---|---|
| "foi um marco para a empresa" | a importância dada pelo autor | travado | equivalente no mesmo grau; "passo" rebaixa a avaliação e reprova |
| "não só vendeu mais, também fidelizou" | relação de soma | travado | virar "vender não basta" troca a tese para insuficiência |
| "segundo a prefeitura, até 300 pessoas podem ter sido afetadas" | atribuição, `até` e `podem` | travado | sem eles, possibilidade atribuída vira fato confirmado |
| "a clínica passou a fechar às 21h, destacando seu compromisso robusto" | o elogio final | livre | não acrescenta informação; o dado travado é o horário |
| "atualizou o servidor, reduzindo a resposta de 480 ms para 190 ms" | o gerúndio final | travado | carrega dado mensurável; apagar perde fato |
| "É vedado o compartilhamento de credenciais. O acesso será revogado imediatamente em caso de descumprimento." | obrigação e consequência | travado | suavizar enfraquece a obrigação e abre margem para disputa |
| "A entrega sai amanhã, mas o prazo oficial continua indefinido." | os dois prazos afirmados | travado | contradição da fonte: não escolher versão; ressalva fora do corpo |

## 5. Quando falta, contradiz ou não dá para saber

- **Falta fato central** sem o qual o texto não existe: pergunte se muda o centro; se não der para perguntar, entregue só o sustentado e declare a lacuna fora do texto, depois dele. Lacuna da fonte não se preenche com invenção.
- **Fonte contraditória ou ambígua** em ponto que muda o sentido: não escolha em silêncio; pergunte ou declare fora do texto. Ambiguidade intencional (humor, suspense, poesia) é travada.
- **Erro óbvio de digitação** sem mudança de sentido: corrija. Se puder mudar sentido, trate como ambiguidade.

## 6. Limites da camada

1. Item travado não some, não enfraquece, não fortalece e não muda de sentido.
2. Item travado na forma fica literal, caractere a caractere.
3. Na dúvida entre travado e livre, travado. Na dúvida entre parar e inventar, parar.

## 7. Conferência final

- [ ] nome, número, data, unidade e link iguais aos da fonte, conferidos um a um
- [ ] atribuição, afirmação e negação iguais, com o mesmo alcance
- [ ] certeza, obrigação, condição e exceção iguais
- [ ] avaliação, conclusão, relação e objetivo iguais
- [ ] voz do autor e registro do gênero preservados
- [ ] nenhum fato novo entrou pelo livre

Havendo Python 3 e item travado na forma, rode `scripts/verificar_travados.py fonte saida --inventario inv.json`: ele valida o schema e confere URL, e-mail, placeholder, código, citação, número e cada `literal`. Sentido, atribuição e grau continuam conferência pela lista acima.
