# SuperWriting — human-writing

Parte da SuperWriting responsável por humanizar texto e remover qualquer característica de IA, para ele ler como uma pessoa escreveria. Fonte oficial única: [`SKILL.md`](SKILL.md).

Antes de trocar uma palavra, ela faz o inventário: separa o que está travado, o que está travado na forma e o que está livre, e humaniza só o livre. Depois trabalha em três etapas, nesta ordem. Primeiro escolhe as palavras de forma natural e humana, removendo característica de IA de estrutura, fluxo e superfície, sem perder fato, grau, avaliação nem voz de quem escreveu. Depois organiza visualmente o texto já humanizado para leitura: parágrafo, respiro, título, lista e destaque para quem varre antes de ler. Por último relê o texto inteiro conferindo o sentido: cada frase faz sentido humano, a ligação entre as ideias está explícita e nada obriga a reler.

Não promete texto indetectável nem aprovação em detector. Remover característica de IA é trabalho sobre o texto, não garantia sobre ferramenta de terceiros, e a qualidade não baixa para parecer humano.

## Instalação

```bash
npx skills add limitbreakingofc/SuperWriting
```

Escolha `human-writing` e o agente de destino nas opções da CLI. Manual, copie a pasta inteira para o diretório de skills da sua ferramenta, ao lado de `super-writing/`:

```bash
cp -r human-writing ~/.claude/skills/human-writing
cp -r super-writing ~/.claude/skills/super-writing
```

Sem acesso a arquivos, cole o corpo de `SKILL.md` sem o cabeçalho YAML. Os módulos de `references/` ficam de fora nesse caminho.

## Licença

MIT, no arquivo [`LICENSE`](LICENSE). Use, copie e adapte mantendo o aviso de copyright.
