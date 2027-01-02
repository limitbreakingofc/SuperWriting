# super-writing

**SuperWriting 4.43** · [Instruções](SKILL.md) · [Licença MIT](LICENSE)

Escreve e revisa mensagens, notícias, artigos e textos de campanha. Em avisos, coloca a decisão e o prazo onde o leitor consegue encontrá-los. Em narrativas, mostra o que mudou e a evidência que levou à descoberta.

## Como usar

Informe o destino do texto, a tarefa e o material disponível. Identifique as partes que já foram aprovadas. Em diagnóstico, a skill aponta a dificuldade e preserva o original. Em correção local, limita a mudança ao trecho pedido.

Instale as seis pastas do ZIP portátil. A [human-writing](../human-writing/SKILL.md) confere a versão final. Para áudio, a [spoken-writing](../spoken-writing/SKILL.md) adapta essa versão. A estrutura de roteiro pertence a [script-structure](../script-structure/SKILL.md), a abertura a [hook-writing](../hook-writing/SKILL.md) e a produção a [super-writing-video](../super-writing-video/SKILL.md).

## Ferramentas opcionais

Os scripts usam Python 3.9 ou superior e a biblioteca padrão. Consulte `--help` para ver os argumentos.

- [Roteamento](scripts/route.py) seleciona as referências necessárias.
- [Validação](scripts/validate_graph.py) confere os caminhos, o índice e os limites de leitura.
- [Análise](scripts/analyze.py) aponta diferenças entre fonte e rascunho para conferência.
- [Perfil de voz](scripts/voice_profile.py) registra traços do autor com consentimento.
