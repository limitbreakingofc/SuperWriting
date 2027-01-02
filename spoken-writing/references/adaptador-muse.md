# Fala no Muse

O destino `muse` em `pt_BR` aceita apenas texto puro. A fala limpa aprovada já é a entrada do motor. O contrato de síntese não prevê SSML, marcas de atuação ou campo de estilo. Uma instrução inserida no texto pode ser lida em voz alta. Não presuma que a conversa ao vivo use o mesmo motor.

## Faça a direção pela escrita

| Se a voz precisar de ajuda | Ajuste na fala limpa |
|---|---|
| Pausa breve | Confira a sintaxe. Use vírgula onde ela cabe ou desloque o aparte. |
| Pausa maior | Termine a ideia antes do ponto ou comece outro parágrafo na mudança de assunto. |
| Ênfase | Aproxime do fim da frase a palavra importante, sem alterar a intenção nem recorrer a maiúsculas em série. |
| Quantidade ou hora | Diga o valor por extenso com a unidade. Preserve a forma de identificadores e siglas protegidas. |
| Pronúncia | Dê contexto antes do termo ambíguo. Teste uma grafia alternativa apenas se a forma estiver livre e puder ouvi-la. |
| Tempo fechado | Corte redundâncias. Parta da velocidade média da voz e use ajustes finos sem sacrificar a compreensão. |

Retire da fala as instruções visuais, as tabelas e a formatação. Guarde o material de consulta em `Notas acompanhantes:`. Se um endereço for necessário para agir, confira se é possível reconhecê-lo pelo som.

## Conferência

Divida textos longos no fim de uma frase. Confira se o primeiro substantivo da parte seguinte ainda tem um referente claro. Escute as emendas. Se mudar a fala, atualize a versão limpa e refaça a aprovação antes de gerar.

Use `scripts/verificar_falado.py` com `--motor` e `--limpo`. Confira a identidade do texto e a ausência de marcações de outros sistemas. Se não houver gravação, deixe a pronúncia e a duração como pendentes.
