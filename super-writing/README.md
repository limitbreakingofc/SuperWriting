# SuperWriting — super-writing

Parte de escrita em geral da SuperWriting, a infraestrutura de escrita humana para agentes de IA. Fonte oficial única: [`SKILL.md`](SKILL.md).

Todo texto entregue passa sempre pela `human-writing` antes da entrega, inclusive recado curto e ajuste pontual, mesmo quando parece limpo: nenhum texto sai sem essa passagem. Use `human-writing` para humanização de texto, sempre antes de `spoken-writing` em qualquer destino de voz, `spoken-writing` para escuta e TTS depois dela, `script-structure` para a ordem das cenas, `hook-writing` para a abertura e `super-writing-video` para embalagem de YouTube e arquivos de produção.

## Instalação

Para instalar as seis skills, extraia o ZIP portátil desta revisão na pasta de skills do seu agente. Para escrita geral, mantenha pelo menos `super-writing` e `human-writing`. A leitura das instruções dispensa Python. Os scripts usam a biblioteca padrão do Python 3.9 ou superior.

Sem acesso a arquivos, cole o corpo de `SKILL.md` sem o cabeçalho YAML. Nesse caso o agente só recebe as instruções do núcleo.

## Licença

MIT, no arquivo [`LICENSE`](LICENSE) e no campo `license` do frontmatter do `SKILL.md`. Use, copie e adapte mantendo o aviso de copyright.

## Roteamento, validação e análise

- [Roteamento](scripts/route.py) seleciona os módulos e informa a estimativa de leitura.
- [Validação](scripts/validate_graph.py) confere o grafo, os links, o índice e os limites de leitura.
- [Análise](scripts/analyze.py) compara o rascunho com a fonte e informa diferenças de forma e conteúdo.
- [Perfil de voz](scripts/voice_profile.py) registra traços do autor a partir de material autorizado.

Consulte `--help` para os argumentos de cada script. A validação integrada e as avaliações editoriais ficam no repositório de desenvolvimento.
