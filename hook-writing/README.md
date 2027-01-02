# hook-writing

**SuperWriting 4.43** · [Instruções](SKILL.md) · [Licença MIT](LICENSE)

Cria, compara e avalia aberturas. Também seleciona trechos literais de entrevistas. Em um aviso, entrega a informação que permite agir. Em uma história, começa pelo que muda a compreensão do caso.

## Como usar

Instale as seis pastas do ZIP portátil no diretório de skills. Informe o público, o formato e as fontes disponíveis. Para selecionar fala real, inclua a transcrição com o contexto de cada trecho.

O modo curto entrega apenas a abertura. O diagnóstico preserva o texto. A [human-writing](../human-writing/SKILL.md) revisa toda entrega. Para voz, a [spoken-writing](../spoken-writing/SKILL.md) vem depois.

## Conferência opcional

O [painel de abertura](scripts/pontuar_gancho.py) usa Python 3 e a biblioteca padrão. Consulte `--help` para os argumentos. A opção `--conciso` lista apenas os critérios aplicáveis que pedem revisão. O programa não conhece a apuração, a intenção do autor nem a resposta do público.

O painel mostra todos os sinais. O campo `conta_na_nota` indica quais entram na nota. Use `--incluir` apenas quando o objetivo exigir `estado_final`, `contraste` ou `previsao`. A opção `--nota-manual` também ativa o critério. Uma exclusão por `--nao-aplica` prevalece.

Para comparar com dados reais, use `--registrar`, `--calibrar` e `--janela` de 7 ou 28 dias. Registros anteriores à 4.43 ainda podem ser lidos. Use um novo arquivo quando mudar a versão da pontuação ou os critérios. Separe também por formato e métrica. Consulte o [guia de diagnóstico](references/diagnostico-dados.md) antes de interpretar os resultados.
