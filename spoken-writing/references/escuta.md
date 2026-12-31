# Escuta: a primeira passagem inteira

Releia em voz alta (ou simule uma escuta sem voltar) contra o inventário e corrija o mínimo onde o ouvido tropeçou, numa passada, sem reabrir etapa.

## Teste de saída

Numa escuta, sem ver e sem voltar, quem ouve sabe assunto e dono antes do detalhe, acompanha uma ideia por frase, reconhece referentes, ouve números/negação/condição com respiro e percebe viradas e fecho sem cansaço.
- **Teste do distraído:** quem vagou segundos reentra no bloco seguinte sem voltar.
- **Teste do molde:** nenhum bloco repete o mesmo desenho (anuncia -> descreve -> benefício) com peso igual nem traz frase portátil que cabe em qualquer assunto. Achou molde: encolha item menor, corte benefício vazio e deixe o essencial respirar.

## Verificador, reparo mínimo e duração

`scripts/verificar_falado.py` checa o mecânico (erro bloqueia; aviso pede justificativa):
- **Texto limpo** (`--sem-tela --inventario inv.json`): marcação vazada, artefato visual, referência a tela, número/moeda/hora/data não expandidos, dígito, caixa alta em série, sigla crua, frase/bloco longos, ritmo uniforme, cotas de pontuação e JSON de 7 campos.
- **Versão marcada** (`--motor MOTOR --limpo limpo.txt --inventario inv.json`): sintaxe por motor (3 rotas Google, ElevenLabs `v4`/`v3`/`v2`, Muse), orçamento de tags, linha de clareza limpa, bytes e diff de palavras contra o texto limpo.

Antes de olhar a fonte, responda pela fala quem afirmou, o quê, quanto e em qual condição; compare com o inventário (o script não valida extenso). Sem áudio gerado, declare revisão textual.

Reparo: nomeie o tropeço -> corrija só trecho e dependências na peça dona (risco em travado vira nota fora) -> releia o entorno uma vez (se voltar, declare problema estrutural). Diagnóstico para aqui. Duração fechada é faixa calibrada pela voz; estourou, corte livre em respiração, nunca acelere nem corte travado.

## Exemplos

| achado na escuta | correção mínima | por quê |
|---|---|---|
| "O diretor falou com o gerente e ele aprovou o orçamento." (fonte confirma o diretor) | "O diretor falou com o gerente e aprovou o orçamento." | corta pronome ambíguo sem eco |
| "O banco revisou o contrato. O banco alterou a taxa. O banco enviou o aditivo." | "O banco revisou o contrato e alterou a taxa. Depois, enviou o aditivo." | desfaz metralhadora (ordem temporal confirmada) |
| "O lote tinha 42 caixas, 3 foram devolvidas e o prejuízo foi R$ 1.800,00 no mês." | "O lote tinha quarenta e duas caixas e três foram devolvidas. O prejuízo no mês foi de mil e oitocentos reais." | número decisivo ganha frase própria |
| "Primeiro, o filtro reduz o ruído. Isso traz mais foco. Segundo, o atalho salva o histórico. Isso traz mais agilidade." | "O filtro reduz o ruído, e o atalho salva o histórico." | quebra molde repetido e corta benefícios vazios |
| "O voo LA 3412 sai às nove da noite." | `LA 3412` fica em dígito, com justificativa | código de voo é forma do dado |

Par contrário: escuta que vira reescrita completa reintroduz frase de página; mexer onde não houve tropeço reprova.

## Conferência

Primeira passagem feita contra o inventário, verificador rodado, correção mínima com entorno relido, conflito em travado fora do texto, duração como faixa e texto já falável devolvido igual.
