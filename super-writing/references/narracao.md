# Página do narrador

Ler ao entregar roteiro para alguém narrar em tela, montar teleprompter ou página de leitura por blocos. A montagem do roteiro e a entrega em dois arquivos moram em [roteiro.md](roteiro.md); a forma falada, em [spoken.md](spoken.md); a leitura em tela comum, em [visual.md](visual.md). Aqui fica só a ferramenta de leitura de quem narra. Modelo pronto para adaptar: [../assets/narracao.html](../assets/narracao.html).

## A página é ferramenta, não documento

Quem narra precisa de três coisas em um relance: onde está, o que fala agora e o que vem depois. A unidade da tela é o bloco de respiração, duas ou três linhas curtas que cabem numa ideia e num fôlego. Um bloco por vez na tela de leitura; o resto do roteiro não disputa atenção com a fala atual.

**O bloco inteiro cabe na tela, sem rolagem.** Vale no celular primeiro, onde a tela é menor: se parte do bloco fica escondida embaixo, o narrador pode esquecer de ler e a narração sai cortada. A página diminui a letra automaticamente até o bloco inteiro aparecer; bloco que mesmo assim fica longo demais volta para a escrita ou se divide em dois, com aviso na tela de edição. Formatação não salva bloco grande demais para a tela e para o fôlego.

## Ler, editar e configurar separados

Três telas, sem misturar:

- **Ler**: só o bloco, barra fina de progresso e um botão discreto para sair da leitura. Nada de configuração, lista de botões ou menu aberto atrapalhando quem fala. Botões de voltar e próximo na tela só se a pessoa pedir; o padrão é escondido.
- **Editar**: cada bloco editável, palavra por palavra, com criar, duplicar, excluir, reordenar e ler a partir de qualquer bloco. Mudou, salva e já aparece na leitura. Bloco longo para a tela do celular ganha aviso e opção de dividir.
- **Configurar**: atalhos, velocidade, pausa, tamanho da letra, tema e aparelho. Configuração se faz antes de gravar, nunca no meio da cena.

Âncora de cena e número do bloco entram discretos, fora da fala, para o narrador se localizar e retomar depois de uma interrupção. Marcação de leitura mínima e sempre igual, como no arquivo de narração: respiro, [pausa] rara, ênfase só na virada, pronúncia só onde tropeça. Cor e contraste significam função, não enfeite: o que não se lê se distingue do que se lê sem precisar de legenda.

## Quem troca o bloco

Padrão: **a pessoa, no botão**, quando termina de falar. A respiração manda, não o relógio; timer puro faz o narrador correr atrás do texto. Duas opções fora do padrão: **híbrido**, o tempo estimado sinaliza que o bloco está pronto e a pessoa troca; **automático**, troca pelo tempo, calculado pelas palavras do bloco em palavras por minuto ajustável, com pausa entre blocos, útil para ensaio de ritmo.

Troca por toque nas laterais da tela no celular, deslize, teclado, clicker, pedal ou botão de Stream Deck. Atalhos configuráveis na própria página: a pessoa clica em definir e aperta a tecla que o botão vai enviar. No OpenDeck, o botão do deck envia essa mesma tecla, por exemplo PageDown para próximo, PageUp para voltar e espaço para pausar; não precisa de plugin próprio para começar. Tecla enviada vai para a janela em foco, então a página de leitura fica em tela cheia ou numa segunda tela, com teste da última tecla recebida na configuração para conferir o mapa antes de gravar. Plugin próprio falando direto com a página só compensa se o foco da janela virar problema no uso real.

## Celular e PC se comportam diferente

A página detecta o aparelho e se adapta sozinha, com opção de forçar o modo na configuração:

- **Celular**: navegação e controles na zona do polegar, campos e botões maiores para toque, bloco inteiro na tela sem rolagem, voltar e próximo por toque nas laterais ou deslize. Editar e configurar também funcionam no celular.
- **PC**: leitura mais ampla, edição em duas colunas, atalhos de teclado e OpenDeck em destaque na configuração, tela cheia para gravar.

## Sincronia com o diretor

A página do narrador é a forma de leitura do arquivo de narração, não uma terceira versão do roteiro. O diretor continua sendo a fonte única ([roteiro.md](roteiro.md)): bloco, cena e fala idênticos nos dois. Palavra mudada na edição da página volta ao diretor e a versão do par sobe junta; página editada circulando sem o diretor atualizado é par divergindo com outro nome. Exportar e importar o roteiro em arquivo serve para levar os blocos entre aparelhos sem redigitar.

## Teste com o narrador

Antes de fechar o formato, quem narra lê uma cena fria, no aparelho e na distância reais de gravação. Tropeço vira dado: bloco longo, quebra errada, letra pequena, botão longe do dedo. Ajusta-se ao narrador e registra-se a preferência para os próximos roteiros. O critério não é a página parecer bonita parada; é terminar a cena sem procurar linha, sem voltar atrás e sem soar como quem está lendo.
