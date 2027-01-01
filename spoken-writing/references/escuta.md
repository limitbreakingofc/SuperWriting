# Escuta: a primeira passagem inteira

Releia em voz alta (ou simule uma escuta sem voltar) contra o inventário e corrija o mínimo onde o ouvido tropeçou, numa passada, sem reabrir etapa.

## Teste de saída

Numa escuta, sem ver e sem voltar, quem ouve sabe assunto e dono antes do detalhe, acompanha uma ideia por frase, reconhece referentes, ouve números/negação/condição com respiro e percebe viradas e fecho sem cansaço.
- **Teste do distraído:** quem vagou segundos reentra no bloco seguinte sem voltar.
- **Teste do molde:** nenhum bloco repete o mesmo desenho com peso igual nem traz frase portátil que cabe em qualquer assunto. Achou molde: encolha item menor, corte benefício vazio e deixe o essencial respirar.

## Verificador, reparo mínimo e duração

`scripts/verificar_falado.py` checa o mecânico (erro bloqueia; aviso pede justificativa):
- **Texto limpo** (`--sem-tela` e `--inventario`): marcação vazada, artefato visual, referência a tela, número/moeda/hora/data não expandidos, dígito, caixa alta em série, sigla crua, frase/bloco longos, ritmo uniforme, cotas de pontuação e JSON de 7 campos.
- **Versão marcada** (`--motor`, `--limpo` e `--inventario`): sintaxe por motor (3 rotas Google, ElevenLabs `v4`/`v3`/`v2`, Muse), orçamento de tags, linha de clareza limpa, bytes e diff de palavras contra o texto limpo.

Antes de olhar a fonte, responda pela fala quem afirmou, o quê, quanto e em qual condição; compare com o inventário (o script não valida extenso). Sem áudio gerado, declare revisão textual.

Reparo: nomeie o tropeço -> corrija só trecho e dependências na peça dona (risco em travado vira nota fora) -> releia o entorno uma vez (se voltar, declare problema estrutural). Diagnóstico para aqui. Duração fechada é faixa calibrada pela voz; estourou, corte livre em respiração, nunca acelere nem corte travado.

## Conferência

Primeira passagem feita contra o inventário, verificador rodado, correção mínima com entorno relido, conflito em travado fora do texto, duração como faixa e texto já falável devolvido igual.
