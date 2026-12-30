# SuperWriting — spoken-writing

Skill que prepara texto já revisado para ser ouvido: narrador humano, podcast, apresentação ou motor de voz. Recebe o texto da escrita em geral — humanizado para a página quando o destino pede — e trabalha em cima dele, sem refazer o trabalho das irmãs.

Ordem das peças:
1. Contrato de escuta + inventário falado (para quem soa, o que não muda, risco sonoro)
2. Orientação (o mapa que o ouvido recebe no lugar da página)
3. Respiração (fôlego, ritmo variado, pontuação-direção)
4. Palavra falável (número por extenso, sigla normal, respelling como hipótese)
5. Escuta + verificador (primeira passagem inteira; código caça o mecânico)
6. Adaptadores Google, ElevenLabs e Muse (tags só com motor nomeado)
7. Prova (só ao gerar: aprovação exata, prévia/A-B, transcrição)

Saída padrão é texto limpo pronto para ler. Versão marcada deriva dele, mesmas palavras, só quando um motor é nomeado. Texto já falável volta igual. Não promete que motor obedeça pausa, ênfase ou pronúncia.

O núcleo [`SKILL.md`](SKILL.md) é o roteador: mapa e grafo, modos, gate falado de cinco perguntas e fronteira com `human-writing`, `super-writing` e `super-writing-video`. As referências em `references/` trazem só gatilho, limite da camada, exceção e exemplo. `scripts/verificar_falado.py` é opcional, só biblioteca padrão do Python; sem ele, os mesmos itens se conferem um a um.
