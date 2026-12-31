# SuperWriting — super-writing

Parte de escrita em geral da SuperWriting, a infraestrutura de escrita humana para agentes de IA. Fonte oficial única: [`SKILL.md`](SKILL.md).

Todo texto entregue passa sempre pela `human-writing` antes da entrega, inclusive recado curto e ajuste pontual, mesmo quando parece limpo: nenhum texto sai sem essa passagem. Use `human-writing` para humanização de texto, sempre antes de `spoken-writing` em qualquer destino de voz, `spoken-writing` para escuta e TTS depois dela, `script-structure` para a ordem das cenas, `hook-writing` para a abertura e `super-writing-video` para embalagem de YouTube e arquivos de produção.

## Instalação

Para instalar as seis skills, extraia o [ZIP portátil](https://github.com/limitbreakingofc/SuperWriting/releases/download/v4.40/SuperWriting-4.40.zip) na pasta de skills do seu agente. Para usar só a escrita geral, copie a pasta `super-writing` completa. O Markdown funciona sem Python. Os scripts usam a biblioteca padrão de Python 3.9 ou superior. Os testes integrados precisam das seis pastas.

Sem acesso a arquivos, cole o corpo de `SKILL.md` sem o cabeçalho YAML. Nesse caso o agente só recebe as instruções do núcleo.

## Licença

MIT, no arquivo [`LICENSE`](LICENSE) e no campo `license` do frontmatter do `SKILL.md`. Use, copie e adapte mantendo o aviso de copyright.

## Roteamento, validação e análise

```bash
# Resolver módulos, modo editorial, seções e orçamento de tokens para uma tarefa
python3 scripts/route.py calibrar_voz --condicao perfil_ou_generos --compact --budget
python3 scripts/route.py argumento --genero ensaio --secoes --budget

# Validar spec Agent Skills, orçamento (--budget), módulos órfãos, duplicatas, links, travessões e índice
# (--ci anota no formato do GitHub Actions; --check-external-links usa rede, o padrão não)
python3 scripts/validate_graph.py --budget
python3 scripts/validate_graph.py --write-index
python3 scripts/validate_graph.py --ci --check-external-links

# CI mínimo: validate_graph + bateria de testes + higiene de prefixo + sincronia de versão entre as partes
python3 scripts/ci_check.py --ci --with-sibling

# Analisar ritmo, MATTR-50, MTLD, ancoragem, aberturas, conectivos, flesch_pt, --por-frase, --genero e lint PT-BR
python3 scripts/analyze.py arquivo.md --lint --publicado --por-frase --genero noticia --json
python3 scripts/analyze.py --diff fonte.txt rascunho.txt --json
python3 scripts/analyze.py --against rascunho.txt amostra1.txt amostra2.txt
python3 scripts/analyze.py arquivo.srt --transcricao --json

# Cartão persistente de voz autoral (cria/atualiza/remove/promove perfil e exporta cartão compacto)
python3 scripts/voice_profile.py criar --nome "Autor" --amostras amostra1.txt -o /tmp/perfil.json
python3 scripts/voice_profile.py prompt /tmp/perfil.json

# Rodar a bateria de testes (estilometria, diff, perfil de voz, grafo, orçamento,
# triggers, benchmark com incerteza, ablação, casos automáticos e harness de evals)
python3 -m unittest discover -s tests -p 'test_*.py' -v

# Listar casos do benchmark científico (36 casos: 15 dev + 21 held_out)
python3 tests/benchmark.py list

# Evals contra modelo: plano sem chamar modelo, e execução real com comando seu
python3 tests/run_evals.py --dry-run
python3 tests/run_evals.py --model-cmd 'seu-comando-de-modelo' --mode triggers --split held_out
```

`tests/` e `research/` servem para manutenção, avaliação científica e rastreabilidade e ficam fora do carregamento diário da skill.
