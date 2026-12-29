# SuperWriting — human-writing

Parte da SuperWriting que humaniza texto, remove característica de IA ou diagnostica característica de IA sem reescrever. Ela foi construída do zero, pedacinho por pedacinho, com cada peça revisada e aprovada antes de entrar. Criar texto do zero, resumir e traduzir são da parte de escrita em geral.

As cinco peças aprovadas, nesta ordem, são o inventário, a escolha da palavra, o ritmo da frase, a organização visual e a conferência do sentido: antes de trocar uma palavra, o inventário separa o que está travado, o que está travado na forma e o que está livre; depois, só no livre, a palavra troca com ganho nomeável, o desenho das frases perde a regularidade artificial e a página perde o molde visual, sem mudar sentido, relação, ordem nem ênfase; por último, o texto inteiro é relido contra o inventário, corrigindo só onde o sentido quebra e sem fato novo. O núcleo traz o mapa das cinco peças; o inventário escrito usa schema fechado e `scripts/verificar_travados.py` confere deterministicamente número, link, citação, código, placeholder e item travado na forma. Fonte oficial única: [`SKILL.md`](SKILL.md), com os procedimentos em [`references/inventario.md`](references/inventario.md), [`references/palavra.md`](references/palavra.md), [`references/ritmo.md`](references/ritmo.md), [`references/visual.md`](references/visual.md) e [`references/sentido.md`](references/sentido.md).

## Instalação

```bash
npx skills add limitbreakingofc/SuperWriting
```

Escolha `human-writing` e o agente de destino nas opções da CLI. Manual, copie a pasta inteira para o diretório de skills da sua ferramenta, ao lado de `super-writing/`:

```bash
cp -r human-writing ~/.claude/skills/human-writing
cp -r super-writing ~/.claude/skills/super-writing
```

## Licença

MIT, no arquivo [`LICENSE`](LICENSE). Use, copie e adapte mantendo o aviso de copyright.
