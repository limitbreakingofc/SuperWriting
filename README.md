![SuperWriting · Seis skills para escrita, roteiro e narração](.github/assets/superwriting.svg)

[Instalação](#instalação) · [Qual skill usar](#qual-skill-usar) · [Referências](#referências) · [Histórico da versão 4.43](super-writing/CHANGELOG.md)

O **SuperWriting** ajuda a escrever e revisar textos, montar roteiros e preparar a narração. Na revisão, as seis skills orientam o agente a preservar a voz do autor e conferir os fatos na fonte original.

## Instalação

1. Baixe [`SuperWriting-4.43.zip`](https://github.com/limitbreakingofc/SuperWriting/releases). Se estiver atualizando, faça uma cópia das seis pastas antigas antes de substituí-las.
2. Use a tabela para escolher o destino e extraia ali as seis pastas. Confira se o arquivo `SKILL.md` está na raiz de cada uma.
3. Abra uma nova sessão para carregar as skills.

| Onde usar | Diretório de destino |
| --- | --- |
| Codex, todos os projetos | `~/.agents/skills/` |
| Codex, só no projeto atual | `.agents/skills/` na raiz do projeto |
| Claude Code, todos os projetos | `~/.claude/skills/` |

Você só precisa de Python 3.9 ou superior para usar os verificadores ou gerar o pacote.

<details>
<summary>Gerar o ZIP, instalar pela CLI ou usar apenas o texto</summary>

Na raiz do clone, escolha um nome de arquivo novo e execute o [empacotador](tools/empacotar.py).

```sh
python3 tools/empacotar.py SuperWriting-4.43.zip --validar
```

O pacote inclui os scripts compartilhados como arquivos comuns. Com Node.js, use a CLI `skills add` e indique a pasta extraída. No empacotador, a opção `--skill` limita o pacote às skills escolhidas. Para testar o pacote completo, use `--validar`. Os testes rodam em uma pasta temporária.

O empacotador inclui as edições locais de arquivos rastreados. O botão **Code → Download ZIP** do GitHub entrega o código-fonte e pode preservar links como texto. Prefira o pacote portátil para instalar.

Se o agente só aceita texto, cole o corpo do `SKILL.md` desejado sem o cabeçalho YAML. Ele terá acesso apenas ao núcleo da skill.

</details>

## Qual skill usar

| Tarefa | Skill |
| --- | --- |
| Escrita, revisão e resumo | [`super-writing`](super-writing/README.md) |
| Humanização, diagnóstico de estilo e organização visual | [`human-writing`](human-writing/README.md) |
| Estrutura e sequência de roteiro | [`script-structure`](script-structure/README.md) |
| Criação e avaliação de aberturas | [`hook-writing`](hook-writing/README.md) |
| Adaptação para narração humana ou TTS | [`spoken-writing`](spoken-writing/README.md) |
| YouTube, arquivos de direção e narração, teleprompter | [`super-writing-video`](super-writing-video/README.md) |

Passe o pedido, a fonte original, as restrições e o texto atual para a próxima etapa. **Todo texto passa por `human-writing` antes da entrega.** Para áudio, pule a organização visual nessa revisão e leve o inventário para `spoken-writing`.

<details>
<summary>Fluxo de trabalho por tipo de entrega</summary>

```mermaid
flowchart LR
  SW["super-writing · texto"] -->|humanizar| HW["human-writing · revisão"]
  ST["script-structure · roteiro"] -->|se precisar de abertura| HK["hook-writing · gancho"]
  HK -->|revisar sempre| HW
  ST -->|abertura já definida| HW
  HW -->|narrar| SP["spoken-writing · fala"]
  SP -->|par de arquivos| VI["super-writing-video · produção"]
  VP["super-writing-video · título e descrição"] --> HW
```

</details>

A página do narrador ([`assets/narracao.html`](super-writing-video/assets/narracao.html)) abre direto no navegador, sem servidor. Mostra um bloco de respiração por vez, sem rolagem, com leitura, edição e configuração separadas.

## Referências

<details>
<summary>Como conferir a entrega</summary>

- **Fidelidade.** Confronte a versão final com a fonte original. Confira a atribuição de cada dado e o alcance de cada condição.
- **Leitura rápida.** Leia só o título e o início de cada bloco. Confira se a impressão que fica respeita as condições da fonte.
- **Voz.** Se o texto já funciona, preserve-o. Antes de cortar uma repetição, confira se ela expressa humor, ritmo ou ênfase.
- **Escopo.** Se o pedido for um diagnóstico, indique o problema e pare. Separe observações e dúvidas do texto pronto para copiar.
- **Narração.** Escute uma vez sem acompanhar o texto. Confira se dá para recontar a ação, os prazos e os limites. O verificador identifica problemas de marcação, mas a resposta de cada motor pode variar.

</details>

<details>
<summary>44 módulos de referência</summary>

| Parte | Módulos | Destaques |
| :--- | :---: | :--- |
| **Humanização** (`human-writing`) | 5 | Inventário (com schema JSON no modo `auditoria`), palavra, ritmo, visual e sentido |
| **Falada** (`spoken-writing`) | 9 | Contrato e inventário falado (7 campos), orientação, respiração, palavra falável, escuta, adaptadores Google (três rotas), ElevenLabs e Muse, e prova ao gerar |
| **Escrita** (`super-writing`) | 12 | Voz e calibração por amostra, narrativa, psicologia, atenção, criatividade, copy, SEO, jornalismo, argumentação, revisor independente e manutenção |
| **Estrutura** (`script-structure`) | 4 | Ideia central, ordem e ciclos, imagens e fechamento, conferência de fontes e promessas |
| **Ganchos** (`hook-writing`) | 4 | Abertura, ciclos, diagnóstico e formatos |
| **Vídeo** (`super-writing-video`) | 10 | Ganchos e ciclo de retenção, diagnóstico de abertura, formatos, dados, transcrição, roteiro, entrega diretor/narração, YouTube e página do narrador |

</details>

<details>
<summary>Ferramentas locais</summary>

Os scripts das seis skills usam a biblioteca padrão do Python. Consulte a opção `--help` de cada ferramenta para ver os argumentos.

| Ferramenta | Verificação |
| --- | --- |
| [Preservação de conteúdo](human-writing/scripts/verificar_travados.py) | Itens literais e números alterados |
| [Fala](spoken-writing/scripts/verificar_falado.py) | Clareza, marcação e compatibilidade com o motor |
| [Roteamento](super-writing/scripts/route.py) | Dependências e custo estimado de leitura |
| [Análise](super-writing/scripts/analyze.py) | Diferenças entre a fonte e a versão revista |
| [Abertura](hook-writing/scripts/pontuar_gancho.py) | Critérios de avaliação do gancho |
| [Estrutura](script-structure/scripts/verificar_estrutura.py) | Promessas, respostas e fontes |
| [Sincronia](super-writing-video/scripts/check_sync.py) | Correspondência das falas por cena |

</details>

<details>
<summary>Arquitetura e manutenção</summary>

- Cada pasta instalada traz `SKILL.md`, referências, scripts, licença e configuração do agente. Testes, relatórios de pesquisa e histórico ficam no repositório, fora do pacote de uso. O [guia de roteamento](AGENTS.md) define a responsabilidade de cada parte.
- Os grafos de [escrita](super-writing/graph.json) e [vídeo](super-writing-video/graph.json) definem entradas, dependências, restrições e orçamentos. Edite o motor comum em `super-writing/scripts/`. O caminho usado para a chamada seleciona o grafo local. A escrita aceita modos editoriais, o vídeo mantém seu contrato de saída.
- O contrato de alertas atende escrita, vídeo e ganchos. A verificação de promessas e fontes fica em `script-structure/scripts/verificar_estrutura.py`. O vídeo usa o mesmo verificador antes de comparar falas.
- O [workflow](.github/workflows/validar.yml) valida o checkout e a distribuição extraída. Os [testes](super-writing/tests/README.md) separam verificações determinísticas da avaliação por modelo.

</details>

[Relatório do piloto 4.43](super-writing/research/PILOTO-4.43.md) · [Validação contínua](https://github.com/limitbreakingofc/SuperWriting/actions/workflows/validar.yml) · [Agent Skills](https://agentskills.io/)

## Licença

Licença MIT. Mantenha o [aviso de copyright](super-writing/LICENSE) ao distribuir cada pacote.
