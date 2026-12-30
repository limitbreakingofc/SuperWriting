# Entrega de roteiro: narração e diretor

Consultar quando o roteiro de vídeo narrado tem cenas ou edição planejadas, narrador e editor são pessoas diferentes, a gravação é em teleprompter ou o roteiro é longo e passa por aprovação. Dispensar em áudio sem cena, vídeo sem fala fixa ou peça curta gravada e editada pela mesma pessoa (salvo pedido dos dois arquivos).

A estrutura do roteiro fica em [roteiro.md](roteiro.md) (+~61 tokens est. fora da rota), a forma falada na parte `spoken-writing`, a embalagem de YouTube em [youtube.md](youtube.md) (+~2235 tokens est. fora da rota) e a página de leitura por blocos em [narracao.md](narracao.md) (+~1629 tokens est. fora da rota).

## Quando entregar dois arquivos, só narração ou só diretor

Roteiro de vídeo narrado com cenas ou edição planejadas sai em dois arquivos sem precisar perguntar: quem narra lê só a fala, e quem monta vê a construção inteira.

- Só narração: quando a fala é a peça inteira e não há cena para montar (áudio, podcast, locução avulsa ou pedido só do texto para ler).
- Só diretor: quando não há fala fixa (apresentador em tópicos, vídeo sem narração ou planejamento inicial com fala marcada como provisória).
- Arquivo único: peça curta gravada e editada pela mesma pessoa dispensa o par, salvo pedido dos dois.

## Fonte única e sincronia integral

O arquivo do diretor é a fonte única; o de narração é extraído dele, nunca escrito em paralelo. Os dois compartilham base de nome (`assunto-diretor.md` e `assunto-narracao.md`), cabeçalho (título, versão, data e duração estimada) e numeração de cenas.

- Mudança de fala nasce no diretor e regenera o trecho na narração; ajuste feito na gravação volta ao diretor antes da próxima entrega.
- Mudança só de imagem ou edição não altera o texto da narração, mas a versão do par sobe junta para não circularem versões descasadas.
- Conferência integral (nunca amostral): extraia as falas do diretor e compare bloco a bloco com a narração, por cena e ordem, palavra por palavra, ignorando apenas marcações de leitura autorizadas (pausa, pronúncia, ênfase e número de cena discreto). Negação, palavra, número e autoria precisam bater; qualquer divergência no meio da cena impede a entrega e aponta cena e linha. Nenhuma marcação de produção pode vazar para a narração, e a duração estimada precisa bater com as palavras faladas.
- Com Python disponível, valide o par deterministicamente com `python3 scripts/check_sync.py assunto-diretor.md assunto-narracao.md`.

## Formato do arquivo de narração

Página de leitura limpa, não documento de produção: cabeçalho curto (título, duração estimada, versão) e apenas o texto falado já preparado pela parte `spoken-writing`, uma respiração por linha, linha em branco nas viradas, espaçamento generoso, sem parede de parágrafo e número de cena discreto entre blocos.

Não inclua título de cena, imagem, link, fonte nem instrução de edição. Marcação mínima e constante: **negrito** na palavra de ênfase só nas viradas; `[pausa]` e `[pronúncia: ...]` raros, nunca lidos em voz alta. Para leitura em tela por blocos sem rolagem, siga [narracao.md](narracao.md) (+~1629 tokens est. fora da rota).

## Formato do arquivo do diretor

Cabeçalho com promessa, público, formato, duração estimada e destino (mais título e miniatura quando fizerem parte da entrega, seguindo [youtube.md](youtube.md) (+~2235 tokens est. fora da rota)). Por cena, inclua apenas os campos com material real; nunca invente para preencher campo vazio:

- Cena N, função: gancho, fixação, bloco, virada ou fechamento, e o que ela precisa fazer com quem assiste.
- Fala: texto exato, idêntico ao da narração.
- Imagem: visual-chave e o que mostra ou prova; origem, crédito e link conferido quando vier de fora.
- Tela: texto curto na tela sem repetir fala nem título.
- Áudio: música, efeito ou silêncio decididos na escrita, nas viradas.
- Edição: corte, transição e *rehook* visual ou sonoro onde a escrita decide.
- Prova e lacuna: fonte do fato afirmado e o que ainda falta confirmar, declarado abertamente.
- Contrato (roteiro longo): promessa do gancho no cabeçalho, pagamento, pergunta aberta, fechamento e afirmação com fonte nas cenas, no formato de [roteiro.md](roteiro.md) (+~61 tokens est. fora da rota); o `check_sync.py` cobra o que foi declarado.

Feche com a checagem da peça: testes sem som e de olhos fechados, links abertos e conferidos e sincronia do par. Detalhe de construção que não muda cena, fala nem edição não entra; o diretor traz o necessário para montar sem adivinhar, não ata do processo.

Arco distribuído entre superfícies: em formato curto, problema pode viver no texto da tela, busca na legenda e pagamento no fim do vídeo (ou variações), desde que cada parte seja encontrável sem caçar e o essencial não fique escondido onde quase ninguém lê. Distribuir não é duplicar: superfície que só repete a vizinha sai, e quem assiste sem abrir a legenda ainda entende assunto e aposta.

Portão barato dos primeiros 30 segundos: em vídeo longo que passa por aprovação, aprove gancho e fixação escritos antes de produzir o vídeo inteiro, porque é esse trecho que decide se o resto é assistido.

Blueprint sonoro antes de filmar: em vídeo narrado longo ou sob aprovação, grave a narração provisória e monte sobre música provisória na linha do tempo antes de filmar ou montar o final. Ouvir ritmo e emoção cedo revela bloco arrastado, virada sem respiro e cena que falta, quando consertar ainda custa pouco. Música provisória é referência de sentimento, não trilha final: licença e troca se resolvem antes de publicar, e blueprint não aprova texto nem substitui a prova da parte falada.

## Exemplo curto da mesma cena nos dois formatos

Narração:
```text
O backup automático estava ligado há seis meses.
Quando o disco queimou, a pasta voltou vazia.
[pausa]
Não foi defeito do aparelho.
```

Diretor:
```text
Cena 1, gancho. Função: abrir aposta e pergunta concreta, sem entregar a causa.
Fala: O backup automático estava ligado há seis meses. Quando o disco queimou, a pasta voltou vazia. Não foi defeito do aparelho.
Imagem: tela do computador mostrando a pasta de projetos vazia logo após restaurar o backup.
Tela: 6 MESES DE BACKUP. 0 ARQUIVOS.
Edição: pausa da fala sobre a pasta vazia; corte seco na frase do defeito.
```
