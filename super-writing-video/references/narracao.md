# Página do narrador

Consultar ao entregar roteiro para narração em tela, montar teleprompter ou página de leitura por blocos. Dispensar em roteiro só em texto ou leitura silenciosa comum.

Módulos relacionados: montagem de roteiro em [roteiro.md](roteiro.md) (+~2743 tokens est. fora da rota), entrega em dois arquivos em [roteiro-entrega.md](roteiro-entrega.md) (+~1451 tokens est. fora da rota), forma falada em `spoken` (`super-writing`, fora da rota: +~6679 tokens est.) e leitura comum em tela em `visual` (`super-writing`, fora da rota: +~5692 tokens est.). Modelo pronto para adaptar: [../assets/narracao.html](../assets/narracao.html).

## A página é ferramenta, não documento

Quem narra precisa enxergar três coisas num relance: onde está, o que fala agora e o que vem depois. A unidade da tela é o bloco de respiração, com duas ou três linhas curtas que cabem numa ideia e num fôlego. Mostre um bloco por vez para que o resto do roteiro não dispute atenção com a fala atual.

O bloco inteiro precisa caber na tela, sem rolagem. Pense no celular primeiro: se parte do bloco fica escondida embaixo, quem narra pode pular linhas e a gravação sai cortada. A página reduz a letra automaticamente até caber tudo; se mesmo assim o bloco ficar grande demais, ele volta para a escrita ou se divide em dois com aviso na edição. Formatação não salva bloco grande demais para a tela e para o fôlego.

## Três telas separadas

Nunca misture leitura, edição e configuração na mesma vista:

- Ler: exibe apenas o bloco atual, barra fina de progresso e um botão discreto para sair da leitura. Botões de voltar e próximo ficam escondidos por padrão e só aparecem se a pessoa ativar.
- Editar: permite editar cada bloco palavra por palavra, criar, duplicar, dividir, excluir, reordenar e começar a ler a partir de qualquer bloco. As mudanças salvam na hora e atualizam a leitura. Blocos longos demais para celular exibem aviso e botão de dividir.
- Configurar: agrupa atalhos, velocidade, pausa, tamanho da letra, tema e modo de aparelho. Configura-se antes de gravar, nunca no meio da cena.

Âncora de cena e número do bloco entram discretos, fora da fala, para facilitar retomadas após interrupções. Mantenha marcação mínima e constante (respiro, `[pausa]` rara, **negrito** só na virada, `[pronúncia: ...]` só onde tropeça). Cor e contraste indicam função; o que não se lê se distingue visualmente do que se lê sem precisar de legenda.

## Troca de blocos e atalhos

O padrão é avanço manual no botão, no ritmo da respiração de quem fala (timer puro faz o narrador correr atrás do texto). Duas opções complementares:

- Híbrido: o tempo estimado sinaliza visualmente quando o bloco está pronto, mas a pessoa continua no controle da troca.
- Automático: avança pelo tempo calculado a partir das palavras por minuto ajustáveis mais a pausa entre blocos, útil para ensaiar ritmo.
- Por voz (opcional, experimental, nunca padrão): ao começar, a página ouve o microfone e avança ao reconhecer as últimas palavras do bloco atual, com *lookahead* simples: se a pessoa já começou o bloco seguinte, as primeiras palavras dele também disparam. A escolha vale só na sessão; ao reabrir, volta ao manual. Avisos honestos, exibidos na configuração: no Chrome o reconhecimento pode enviar o áudio para a nuvem do navegador, exige HTTPS ou localhost e pode falhar ou nem existir em alguns navegadores. Sem suporte ou com erro, a página avisa e degrada para o avanço manual sem travar a leitura; o botão continua valendo a qualquer momento. Só prometa o modo depois de testar no aparelho e no navegador reais de gravação.

Suporte a toque nas laterais da tela, deslize no celular, teclado, *clicker*, pedal ou botão de Stream Deck e OpenDeck. Os atalhos são configuráveis na própria página: clique em Definir e aperte a tecla desejada. No OpenDeck, configure o botão para enviar a mesma tecla (como `PageDown` para próximo, `PageUp` para voltar e `Space` para pausar), sem precisar de plugin próprio para começar. Como teclas vão para a janela em foco, use tela cheia ou segunda tela e confira o indicador de última tecla recebida antes de gravar. Plugin próprio falando direto com a página só compensa se o foco da janela virar problema no uso real.

## Adaptação entre celular e PC

A página detecta o aparelho automaticamente e permite forçar o modo na configuração:

- Celular: navegação e controles na zona do polegar, campos maiores para toque, bloco inteiro sem rolagem e troca por toque nas laterais ou deslize. Edição e configuração funcionam completas no celular.
- PC: leitura ampla, edição em duas colunas, atalhos de teclado e OpenDeck em destaque e opção de tela cheia.

## Persistência, importação e sincronia com o diretor

A página do narrador é a interface de leitura do arquivo de narração, não uma terceira versão do roteiro. O arquivo do diretor continua sendo a fonte única ([roteiro.md](roteiro.md) (+~2743 tokens est. fora da rota)): cena, bloco e fala precisam bater integralmente. Toda edição de fala feita na página volta ao diretor e a versão do par sobe junta.

Para evitar perda ou mistura de roteiros no navegador:

- Separe preferências de uso (atalhos, tema, fonte, velocidade) do conteúdo do roteiro.
- Salve o conteúdo por chave de projeto e revisão, incluindo identidade (`id`, `revision`, `title`) no arquivo exportado. Assim, abrir outro projeto ou uma revisão nova não sobrescreve nem esconde o rascunho anterior, e rascunhos salvos de outro projeto ou revisão podem ser oferecidos para recuperação sem abrir por cima.
- Valide todo o arquivo JSON importado antes de tocar no estado atual: se algum bloco vier sem linhas válidas ou com tipo errado, informe o número do bloco e mantenha o roteiro atual intacto e exportável.

## Teste real com o narrador

Antes de fechar o formato, faça quem narra ler uma cena fria no aparelho e na distância reais de gravação. Cada tropeço vira dado prático (bloco longo, quebra errada, fonte pequena ou botão fora de alcance). Ajuste ao narrador e registre a preferência para os próximos roteiros. O critério não é a página parecer bonita parada, e sim terminar a cena sem procurar linha, sem voltar atrás e sem soar como alguém lendo.
