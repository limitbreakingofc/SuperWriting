# Fala no ElevenLabs

Confirme modelo, voz e idioma. Use somente voz própria ou voz clonada com consentimento documentado. Comece com a fala limpa aprovada. Só acrescente uma marca se a pontuação e a voz não resolverem a dificuldade.

## Escolha do modelo

| Destino | Parâmetro local | Uso |
|---|---|---|
| Eleven v4 | `elevenlabs-v4` | Leitura expressiva com marcas de áudio e continuidade entre trechos quando disponível. |
| Eleven v3 | `elevenlabs-v3` | Leitura expressiva com marcas de áudio. |
| Multilingual v2 | `elevenlabs-v2` | Narração longa em registro estável. |
| Flash v2.5 | `elevenlabs-v2` | Prévia econômica. Confirme a parte crítica na voz final. |

Confira se a conta e a versão do serviço aceitam o recurso. O parâmetro local seleciona as verificações do script.

## Eleven v4 e v3

Use marcas de áudio entre colchetes. O contrato inclui `[short pause]`, `[long pause]`, `[whispers]` e `[sighs]`. Não use SSML ou `<break>`. Evite orientar a voz a expressar uma emoção ausente do texto. Reserve maiúsculas para uma palavra que a fonte já enfatiza.

Se a direção dominar a fala, retire a marca e teste de novo. Estabilidade baixa pode exagerar o efeito. Estabilidade alta pode apagá-lo. Evite extremos de velocidade.

No v4, confirme o suporte a IPA entre barras antes de testar a pronúncia de um item ambíguo. Para nomes recorrentes, prefira o dicionário de pronúncia do projeto. Divida a fala em fim de frase e confira a continuidade de timbre e ritmo nas emendas. Use `context stitching` quando o modelo oferecer o recurso.

## Multilingual v2 e Flash v2.5

A única marca prevista aqui é `<break>` com o atributo `time` de até três segundos. Muitas pausas podem desestabilizar a voz. O suporte a fonema SSML do Flash v2 em inglês não resolve a pronúncia do português.

## Conferência

Mantenha as quantidades por extenso e a leitura das siglas conforme o texto aprovado. Deixe dados decisivos livres de efeitos. Compare as palavras com `scripts/verificar_falado.py`, `--motor` e `--limpo`. Confira na gravação se a voz respeitou o ritmo e os literais sem ler a marcação.
