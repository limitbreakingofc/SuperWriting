# Escuta: a primeira passagem inteira

Releia em voz alta — ou simule a primeira escuta sem voltar — contra o inventário e corrija o mínimo onde o ouvido tropeçou. Uma passada, sem reabrir etapa.

## Teste de saída

Numa única escuta, sem ver e sem voltar, quem ouve:
- sabe assunto e dono antes do detalhe e acompanha uma ideia por frase;
- reconhece cada referente, ouve número, negação e condição certos com respiro;
- percebe viradas e fecho sem cansaço, com pouso e reancoragem após trecho denso;
- **teste do distraído**: quem vagou segundos reentra no bloco seguinte sem voltar;
- **teste do molde**: nenhum bloco repete o mesmo desenho (anuncia, descreve, fecha com benefício) com peso igual para item grande e pequeno, nem traz frase portátil que serve para qualquer assunto. Achou molde: encolha item menor, corte benefício genérico e deixe o essencial respirar.

## Verificador determinístico

`scripts/verificar_falado.py` checa o mecânico (erro bloqueia; aviso pede justificativa):
- **Texto limpo** (`--sem-tela --inventario inv.json`): marcação vazada, artefato visual (markdown, link, e-mail, código, parêntese), referência a tela, número/moeda/hora/data não expandidos, dígito, caixa alta em série, sigla crua, frase/bloco longos, ritmo uniforme, cotas de pontuação e JSON de 7 campos.
- **Versão marcada** (`--motor MOTOR --limpo limpo.txt --inventario inv.json`): sintaxe por motor (3 rotas Google, ElevenLabs `v4`/`v3`/`v2`, Muse), orçamento de tags, linha de clareza limpa, limite de bytes e diff de palavras contra o texto limpo.

Antes de olhar a fonte, responda pela fala: quem afirmou, o quê, quanto e em qual condição? Compare com o inventário (o script não valida números por extenso). Sem áudio gerado, declare revisão apenas textual.

## Correção mínima e duração

1. Nomeie o tropeço (dono perdido, fôlego estourado, número colado, virada invisível, choque de boca).
2. Corrija só trecho e dependências na peça dona; risco em travado vira nota fora do texto.
3. Releia o entorno uma vez; se voltar, declare problema estrutural fora do texto. Diagnóstico para aqui, sem reescrever.
4. Duração fechada é faixa calibrada pela voz (nunca segundos exatos sem ouvir); estourou, corte livre em respiração, nunca acelere nem corte travado.

## Exemplos

| achado na escuta | correção mínima | por quê |
|---|---|---|
| "O diretor falou com o gerente e ele aprovou o orçamento." (fonte confirma o diretor) | "O diretor falou com o gerente e aprovou o orçamento." | corta pronome ambíguo e mantém o sujeito sem eco |
| "Ela abriu a porta. Ela acendeu a luz. Ela pegou a chave." | "Ela abriu a porta e acendeu a luz. Depois, pegou a chave." | desfaz metralhadora (com ordem temporal confirmada) |
| "O lote tinha 42 caixas, 3 foram devolvidas e o prejuízo foi R$ 1.800,00 no mês." | "O lote tinha quarenta e duas caixas e três foram devolvidas. O prejuízo no mês foi de mil e oitocentos reais." | número decisivo ganha frase própria para pousar |
| "Primeiro, o filtro reduz o ruído. Isso traz mais foco. Segundo, o atalho salva o histórico. Isso traz mais agilidade." | "O filtro reduz o ruído, e o atalho salva o histórico." | quebra molde repetido e corta benefícios genéricos sem fonte |
| "O voo LA 3412 sai às nove da noite." | `LA 3412` fica em dígito, com justificativa | código de voo é forma do dado |

Par contrário: escuta que vira reescrita completa reintroduz frase de página; mexer onde o ouvido não tropeçou reprova.

## Conferência

Cinco perguntas do gate falado sobre o todo: primeira passagem feita contra o inventário, verificador rodado (ou conferência item a item), correção mínima com entorno relido, conflito em travado anotado fora, duração como faixa e texto já falável devolvido igual.
