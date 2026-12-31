# YouTube

Consultar para título, miniatura, descrição de vídeo/canal, CTA de abertura animado, Shorts, comentário fixado ou comunidade. Dispensar em texto fora da plataforma ou correção pontual de grafia. Confira regras atuais da plataforma antes de afirmar comportamento do YouTube. Relacionados: [roteiro.md](roteiro.md) (+~151 tokens est. fora da rota), [ganchos.md](ganchos.md) (+~87 tokens est. fora da rota) e [gancho-transcricao.md](gancho-transcricao.md) (+~131 tokens est. fora da rota).

## Título, miniatura e busca

- **Título + miniatura** formam uma embalagem única: título traz assunto, dúvida e palavra-chave na frente (celular corta o fim); miniatura traz sentimento em poucas palavras sem repetir o título. Use âncora concreta (obra, pessoa, número, consequência) na medida da entrega.
- **Busca:** em vídeo de busca, escolha a frase real mais específica que o vídeo responde por inteiro e use-a naturalmente no título e na abertura da descrição, sem lista de palavras-chave nem nota artificial de SEO.

## CTA de abertura com animação fixa

Use **somente** quando o canal tiver animação fixa de like/inscrição/sininho ou o pedido solicitar; sem animação, peça ação só depois da primeira entrega de valor.

Quando aplicável, entra logo após o gancho (5–7 s, micro-pausa entre ações):
1. **Ponte ligada ao vídeo:** nasce da última frase do gancho, na voz de quem apresenta (ponte genérica volta para a escrita).
2. **Três ações na ordem da animação:** *like*, *inscreva-se*, *ative o sininho* (uma por linha na narração; ponto marcado no diretor conforme [roteiro.md](roteiro.md) (+~151 tokens est. fora da rota)).
3. **Retorno imediato ao assunto:** reabra a promessa do gancho sem gíria forçada nem vinheta copiada.

Não faça segundo pedido igual no meio. Se a retenção cair ali, encurte a ponte, adie ou remova.

## Descrição de canal e de vídeo

- **Canal:** curta (< 1 min de leitura), só fatos confirmados (sem inventar quadros, metas ou frequência).
- **Vídeo (use só os itens aplicáveis, nesta ordem; o essencial vem antes do "Mostrar mais"):**
  1. **Abertura (1–2 frases):** assunto e o que quem assiste descobre.
  2. **Resumo curto:** o que o vídeo cobre, na ordem real, com termo de busca em frase natural.
  3. **Pergunta (opcional):** uma só, ligada ao assunto.
  4. **Aviso de spoiler (se houver):** antes dos capítulos (e antes do resumo se este entregar surpresa).
  5. **Link da fonte/vídeo reagido:** com rótulo, antes dos capítulos. Só inclua link depois de abrir e confirmar que funciona e aponta para o destino certo; sem internet, preserve só se pedido explicitamente e avise fora da descrição (distinga sempre link preservado, aberto e destino confirmado).
  6. **Capítulos:** tempos reais do vídeo final, títulos curtos com a palavra reconhecível na frente.
  7. **Vídeo relacionado / playlist**, **contato comercial** e **créditos** no rodapé (sem repetir redes já no perfil do canal).
  8. **Hashtags (última linha):** capitalizadas (`#CinemaEmCasa`); sugestão editorial de 4 (3 temáticas específicas + 1 do canal se fornecida, nunca inventada). Acima de 60 hashtags o YouTube ignora todas.

Forma visual: linha em branco entre blocos, um link por linha com rótulo, mesmo esqueleto entre vídeos. Em correção pontual, não reformate tudo.

## Conferência mecânica

Rode `python3 scripts/validar_embalagem.py --titulo "..." --miniatura "..." --descricao descricao.md`. **Erros (bloqueiam):** título > 100 chars, descrição > 5000 chars, > 60 hashtags, capítulo morto (1º ≠ `00:00`, < 3 capítulos, < 10 s entre eles ou fora de ordem). **Avisos (conferir a olho):** corte no celular (~50–55 chars), caixa alta excessiva, dois-pontos de revelação, miniatura longa ou repetindo título, hashtags fora do padrão. Link continua exigindo abertura real.
