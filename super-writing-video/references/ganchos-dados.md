# Ganchos com dados: pesquisar, gerar e avaliar

Consultar quando houver dados de desempenho, rubrica, biblioteca de exemplos ou avaliação comparativa. Dispensar para abertura simples ou adaptação sem dados: use [ganchos.md](ganchos.md) e [ganchos-formatos.md](ganchos-formatos.md) (+~1318 tokens est. fora da rota). Resultado esperado: critérios com fonte declarada e opções avaliadas sem transformar correlação em causa.

## 1. Pesquisar sem distorcer os dados

Com dados de desempenho, a pesquisa vem antes da opinião.

- Um canal por vez: analise cada canal separadamente. Misturar públicos e estilos achata o sinal numa média que não descreve ninguém.
- Corte transparente: dentro de um canal e período comparável, ordene pela métrica relevante e procure o vão natural entre vencedores e demais. Sem vão visível, use a mediana do canal e declare o corte para poder ajustá-lo.
- Filtros explícitos: remova o que infla o número sem ensinar estrutura de gancho, como publi ou impulsionamento (divulgação, patrocinador ou engajamento desproporcionalmente baixo para o alcance) e peças pessoais fora do tema. Liste cada item excluído com o motivo. Engajamento baixo é indício, não prova; limiar fixo não atravessa plataformas sem declarar a base. Em caso duvidoso, mostre se a conclusão muda incluindo ou retirando a peça.
- Clique e permanência respondem a perguntas diferentes: tema, miniatura, momento e tamanho do canal também movem a métrica. Sem curva de retenção, nunca atribua saída a uma frase específica. Amostra pequena sustenta hipótese, não lei.

## 2. Extrair e comparar padrões

Recorte cada gancho no ponto real em que ele vira de fazer ficar para entregar, sem contagem fixa de frases. Compare vencedores e perdedores em pelo menos três eixos:

- Psicologia acionada: contraste, credibilidade, urgência real, identificação.
- Palavras e enquadramento: número, nome, resultado específico, prazo real.
- Estrutura gramatical: declaração ou pergunta, extensão, onde a informação decisiva cai, voz ativa ou passiva, além do que o material mostrar em ritmo, comprimento, especificidade e prova.

Um padrão presente em dois ou mais canais é candidato a princípio do nicho. Divergência entre canais também é achado, pois mostra qual estilo combina com quem escreve.

## 3. Montar a rubrica e a biblioteca

- Rubrica: combine os princípios universais de [ganchos.md](ganchos.md) (contexto rápido, clareza, contraste, especificidade real, dose de valor no gancho e credibilidade como bônus) com critérios personalizados da análise. Critério personalizado só entra com fonte: canal, exemplos de vencedor e perdedor, período e amostra. Sem exemplo, é opinião disfarçada; se sobrepor a outro, funda. Guarde como dado do projeto (com data e filtros), nunca como regra universal. Havendo material, reserve vídeos recentes fora da construção para validar se os critérios continuam úteis.
- Biblioteca por canal: registre cada vencedor com rótulo curto, desempenho, texto original para estudo e estrutura com espaços substituíveis.

## 4. Gerar e avaliar opções

Gere opções por duas vias: adaptando estruturas da biblioteca e criando originais pela rubrica. Todo formato adaptado passa por três filtros:

1. A estrutura aceita esse tema sem exigir número ou prova que o material não tem.
2. O tom do formato combina com o tom do tema.
3. Depois de trocar os termos, a frase soa como algo que uma pessoa diria em voz alta.

Se falhar um filtro, descarte o formato para aquele tema. Quantidade pedida não é cota: opção fraca não entra para completar lista.

Avalie de forma holística, nunca por contagem de princípios. Um tema conceitual sem número disponível não perde ponto por especificidade se clareza e contraste estão fortes; um gancho que cumpre toda a lista sem abrir previsão continua fraco.

Descarte ou reescreva opções abaixo do nível e ordene as aprovadas indicando de qual formato vieram e uma nota curta do porquê. Se o usuário enviou um gancho próprio, avalie linha a linha pela mesma rubrica, sem inflar a nota, ordene-o ao lado das geradas e devolva reescritas por caminhos diferentes (estrutura, promessa, especificidade ou prova), dizendo o que mudou e por que ficou mais forte. Trocar sinônimo não é caminho novo.

## 5. Registro mínimo da comparação

Registre sempre: canal, formato, duração, janela de observação, métrica, período, tamanho da amostra, critério de corte e exclusões. Observação de um canal não vira regra da skill.

## 6. Retenção: ler a curva e lembrar no próximo roteiro

Com o CSV de retenção exportado do YouTube Studio, leia a curva com `python3 scripts/retencao.py retencao.csv` em vez de julgar o gráfico no olho. O leitor aceita cabeçalhos em português e inglês (tempo em segundos, relógio ou percentual do vídeo, retenção absoluta), e o formato esperado está no cabeçalho do script. Com arquivo de marcos (`mm:ss texto da fala ou do quadro`), passe `--marcos marcos.txt` para ligar cada queda ao que estava na tela ou sendo dito.

- Janela honesta: a exportação traz no máximo cerca de 100 pontos, então queda é janela entre dois pontos medidos ("entre 00:15 e 00:30"), nunca segundo exato inventado. Sem curva, continua valendo a regra da seção 1: não atribua saída a uma frase específica.
- Sair versus pular: quem abandona o vídeo e quem pula para frente pedem consertos opostos, mas a curva sozinha não separa os dois. Só separe quando a exportação trouxer colunas de saída e pulo; sem elas, declare a limitação e trate a causa como hipótese.
- Notas por canal: grave cada leitura com `--notas notas-do-canal.md --canal "..." --video "..."` (append datado, Markdown ou JSON, arquivo escolhido pelo usuário, um por canal). Antes de roteiro novo daquele canal, releia as últimas notas (`--ler-notas`) e deixe a hipótese registrada mudar a abertura ou o bloco; nota que ninguém relê é arquivo morto.
- Limites do dado: dado público de outro canal não expõe retenção nem CTR, então comparação externa usa só o que é público. Para achar vídeo fora da curva dentro do próprio canal, outlier é visualizações divididas pela mediana do próprio canal em período comparável, com confiança declarada pelo tamanho da amostra: poucos vídeos, hipótese fraca.

## 7. Pontuador de gancho calibrado no próprio canal

Para avaliar abertura com número conferível, rode `python3 scripts/pontuar_gancho.py "texto do gancho"`. O painel pontua sujeito, ação, estado final concreto, contraste, pergunta ou previsão formulável, especificidade ou âncora e clareza sem confusão, de 0 a 2 por critério, com evidência e conserto por critério. A nota final é o elo mais fraco, nunca a média: um critério quebrado derruba a abertura mesmo com os outros fortes. A leitura mecânica é triagem por marcas de texto; quem escreve confirma ou corrige com `--nota-manual criterio=0|1|2`, e critério sem material no tema sai com `--nao-aplica` em vez de perder ponto inventado, como manda a avaliação holística da seção 4.

Calibração é no canal de quem usa, nunca em fórmula importada: ao publicar, registre gancho e nota com `--registrar registro-do-canal.json --resultado VALOR --janela 7` e de novo aos 28 dias, na métrica que o canal acompanha (visualizações, retenção ou razão para a mediana do canal). Com oito ou mais registros, `--calibrar` confere se a nota separa acerto de erro naquele canal. Se não separar, o script declara e a nota se aposenta como número: fica só o diagnóstico por critério, ou os critérios se recalibram com os exemplos reais do canal. Nota de gancho nunca promete viralidade, CTR ou retenção.
