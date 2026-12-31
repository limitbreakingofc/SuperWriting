# Página do narrador

Consultar ao entregar roteiro para narração em tela, teleprompter ou leitura por blocos. Dispensar em roteiro só em texto. Relacionados: [roteiro.md](roteiro.md) (+~151 tokens est. fora da rota), [roteiro-entrega.md](roteiro-entrega.md) (+~806 tokens est. fora da rota), `spoken-writing` (forma falada) e modelo [../assets/narracao.html](../assets/narracao.html).

## Unidade e três telas separadas

A unidade é o bloco de respiração (2–3 linhas curtas, uma ideia por fôlego), mostrado um por vez sem rolagem (celular primeiro). Se a fonte reduzida ainda não couber, divida o bloco na edição.

Separe sempre as três vistas:
- **Ler:** só o bloco atual, barra fina de progresso e botão discreto de sair (voltar/próximo ocultos por padrão). Âncora de cena e nº do bloco discretos; marcação mínima (`[pausa]`, **negrito** só na virada, `[pronúncia: ...]`).
- **Editar:** editar palavra a palavra, criar, duplicar, dividir, excluir, reordenar e iniciar leitura de qualquer bloco, com aviso em bloco longo demais para celular.
- **Configurar:** atalhos, velocidade, pausa, fonte, tema e modo de aparelho (antes de gravar).

## Avanço, atalhos e dispositivos

Padrão: **manual** (no fôlego do narrador). Opções: **híbrido** (sinal visual de tempo, troca manual), **automático** (WPM + pausa, para ensaio) e **por voz** (experimental, só na sessão, com *lookahead* simples; exige HTTPS/localhost, pode enviar áudio à nuvem do navegador no Chrome e degrada para manual em erro; só prometa após testar no aparelho real).

Atalhos configuráveis: toque nas laterais, deslize, teclado, *clicker*, pedal, Stream Deck / OpenDeck (ex.: `PageDown`, `PageUp`, `Space` na janela em foco). Detecção automática com ajuste manual para **celular** (zona do polegar, sem rolagem) e **PC** (edição em 2 colunas, tela cheia).

## Sincronia, persistência e teste real

A página é interface do arquivo de narração; o diretor continua fonte única ([roteiro.md](roteiro.md) (+~151 tokens est. fora da rota)). Toda edição de fala volta ao diretor e sobe a versão do par.

No navegador: separe preferências do conteúdo; salve por projeto e revisão (`id`, `revision`, `title`) oferecendo recuperação sem sobrescrever outro roteiro; valide JSON importado antes de alterar o estado atual. Antes de fechar o formato, teste uma cena fria no aparelho e distância reais de gravação.
