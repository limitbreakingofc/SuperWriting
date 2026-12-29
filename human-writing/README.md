# SuperWriting — human-writing

Parte da SuperWriting que, no desenho final, humaniza texto e remove característica de IA. Ela está sendo construída do zero, pedacinho por pedacinho, com cada peça revisada e aprovada antes de entrar.

Hoje a única peça aprovada é o inventário: antes de trocar uma palavra, ele separa o que está travado, o que está travado na forma e o que está livre. Fonte oficial única: [`SKILL.md`](SKILL.md), com o procedimento em [`references/inventario.md`](references/inventario.md).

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
