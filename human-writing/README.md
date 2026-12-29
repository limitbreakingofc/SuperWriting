# SuperWriting — human-writing

Skill para humanizar textos, reduzir marcas artificiais de IA ou diagnosticar padrões sem reescrever. O foco é melhorar a leitura sem alterar fatos, números, links, condições, atribuições ou intenção.

Ordem das etapas:
1. Inventário (o que trava vs. o que pode mudar)
2. Palavra (trocas com ganho claro, sem inflar ou inventar)
3. Ritmo (quebra de simetria sem perder hierarquia)
4. Visual (respiro, listas e destaques sem reordenar argumentos)
5. Sentido (conferência final contra a fonte e os itens travados)

Se o texto já estiver limpo, ou exigir suposição para fechar, ele volta sem mexer no ponto, com a ressalva fora do corpo principal.

O núcleo [`SKILL.md`](SKILL.md) é o roteador: mapa das cinco etapas, três modos de inventário (curto, padrão e auditoria com JSON), gate global de cinco perguntas, fallback para voz sem amostra e formato de saída de cada modo. As referências em `references/` trazem só gatilho, limite da camada, exceção e exemplo: [`inventario.md`](references/inventario.md), [`palavra.md`](references/palavra.md), [`ritmo.md`](references/ritmo.md), [`visual.md`](references/visual.md) e [`sentido.md`](references/sentido.md). `SKILL.md` e `scripts/verificar_travados.py` são versionados junto das referências; sem o script, a verificação mecânica é opcional e os mesmos itens se conferem um a um.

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
