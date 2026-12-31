# YouTube

Consultar para título, miniatura, descrição, CTA animado, Shorts, comentário fixado ou comunidade. Confira regras atuais da plataforma antes de afirmar comportamento do YouTube. Relacionados: [roteiro.md](roteiro.md) (+~151 tokens est. fora da rota), [ganchos.md](ganchos.md) (+~87 tokens est. fora da rota), [gancho-transcricao.md](gancho-transcricao.md) (+~131 tokens est. fora da rota).

## Título, miniatura e busca

- **Embalagem única:** título traz assunto, dúvida e palavra-chave na frente (celular corta o fim); miniatura traz sentimento em poucas palavras sem repetir o título; âncora concreta na medida da entrega.
- **Busca:** escolha a frase real mais específica que o vídeo responde por inteiro e use-a naturalmente no título e na abertura da descrição, sem lista de palavras-chave.

## CTA de abertura com animação fixa

Use **somente** com animação fixa de like/inscrição/sininho ou pedido explícito; sem animação, peça ação só após a primeira entrega. Entra logo após o gancho (5–7 s): (1) ponte nascida da última frase do gancho na voz do apresentador; (2) *like*, *inscreva-se*, *ative o sininho* nessa ordem (uma por linha na narração; ponto marcado no diretor conforme [roteiro.md](roteiro.md) (+~151 tokens est. fora da rota)); (3) retorno imediato ao assunto sem gíria forçada. Não repita no meio; se a retenção cair ali, encurte, adie ou remova.

## Descrição e conferência mecânica

- **Canal:** < 1 min de leitura, só fatos confirmados.
- **Vídeo (use só o aplicável; o essencial vem antes do "Mostrar mais"):** (1) abertura em 1–2 frases com assunto e descoberta; (2) resumo curto na ordem real com termo de busca natural; (3) pergunta opcional ligada ao assunto; (4) aviso de spoiler antes dos capítulos (e antes do resumo se este revelar surpresa); (5) link da fonte/vídeo reagido com rótulo antes dos capítulos, só após abrir e confirmar destino (sem internet, preserve só se pedido e sinalize fora); (6) capítulos reais com palavra reconhecível primeiro; (7) relacionado/playlist, contato e créditos no rodapé (sem repetir redes do perfil); (8) hashtags na última linha capitalizadas (`#CinemaEmCasa`; sugestão de 3 temáticas + 1 do canal se fornecida; > 60 o YouTube ignora todas). Mantenha linha em branco entre blocos e não reformate tudo em correção pontual.
- **Validador:** `python3 scripts/validar_embalagem.py --titulo "..." --miniatura "..." --descricao descricao.md`. Erros bloqueiam (título > 100 chars, descrição > 5000, > 60 hashtags, capítulo morto); confira a olho avisos de corte (~50–55 chars), miniatura e abertura real de links.
