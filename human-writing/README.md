# SuperWriting — human-writing

Parte da SuperWriting que, no desenho final, humaniza texto e remove característica de IA. Ela está sendo construída do zero, pedacinho por pedacinho, com cada peça revisada e aprovada antes de entrar.

As cinco peças aprovadas, nesta ordem, são o inventário, a escolha da palavra, o ritmo da frase, a organização visual e a conferência do sentido: antes de trocar uma palavra, o inventário separa o que está travado, o que está travado na forma e o que está livre; depois, só no livre, a palavra troca com ganho nomeável, o desenho das frases perde a regularidade artificial e a página perde o molde visual, sem mudar sentido, relação, ordem nem ênfase; por último, o texto inteiro é relido contra o inventário, corrigindo só onde o sentido quebra e sem fato novo. Fonte oficial única: [`SKILL.md`](SKILL.md), com os procedimentos em [`references/inventario.md`](references/inventario.md), [`references/palavra.md`](references/palavra.md), [`references/ritmo.md`](references/ritmo.md), [`references/visual.md`](references/visual.md) e [`references/sentido.md`](references/sentido.md).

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
