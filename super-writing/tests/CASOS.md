# Casos editoriais fixos

São 134 casos fixos de regressão, ED-01 a ED-134. Cada caso traz pedido e
material, modo esperado, resultado aceitável e falha que reprova. As tabelas
completas ficam nos arquivos de detalhe no fim deste documento; abra só o
intervalo do caso em avaliação. Os critérios ficam fora da entrada do gerador.

Mapa com o kit anterior: ED-01 = ED-18 do kit e ED-02 = ED-21 do kit. Caso
novo ganha ID novo, nunca sobrescreve um número existente. Comprimento de
frase não prova qualidade.

## Verificação automática e leitura

- `[auto]`: verificação exata por `tests/casos.py`, por exemplo
  `python3 tests/casos.py ED-01 saida.txt`. São 6 casos: ED-01, ED-02, ED-17,
  ED-24, ED-109 e ED-127.
- `[parcial]`: `casos.py` confere só a forma determinística e deixa a
  fidelidade pendente para leitura. São 17 casos: ED-03, ED-07, ED-09, ED-10,
  ED-13, ED-19, ED-23, ED-35, ED-36, ED-37, ED-39, ED-40, ED-41, ED-42,
  ED-46, ED-89 e ED-128. Exceção: em ED-10, formulações completas reconhecidas
  pelo script aprovam também a fidelidade; paráfrase fora do conjunto fica
  pendente.
- Sem marca: caso de leitura editorial, sem checagem mecânica honesta. São os
  outros 111 casos.
- Pendente permanece pendente, nunca vira aprovado. Resposta ausente é
  pendente, não reprovação.

## Avaliação comparativa

Mesmas entradas e condições nas duas versões, sessões independentes quando
possível, ordem alternada e versão oculta do avaliador. Dimensões de 0, 1 ou 2,
ou não se aplica: fidelidade, precisão, clareza, voz, ritmo e formato. Reprova
direto citação inventada, inversão de sentido, número alterado ou limite
explícito descumprido. Autoavaliação não é teste cego.

Nos blocos de compreensão, carisma e voz, os critérios são definidos antes das
respostas. Nos de compreensão e de voz, o material é novo, separado dos
exemplos de treino.

- Compreensão e voz própria (ED-13 a ED-18): separar antes de gerar a ideia
  principal, os fatos que sobrevivem e a conclusão proibida. Perguntar ao
  leitor conforme a tarefa: o que aconteceu, o que faria agora, o que levou à
  escolha, o que é certeza e o que é interpretação, onde perdeu o fio.
- Carisma e leveza (ED-19 a ED-25): risada não é a meta. Entendeu de primeira,
  sentiu-se respeitada e quis continuar ouvindo já é bom sinal.
- Estudo de voz para quem ouve pela primeira vez (ED-26 a ED-33): oito tipos
  da parte 5 do estudo de 27/12/2026. Comparar com os mesmos fatos, sessões
  independentes, primeira resposta guardada e gabarito fora da entrada do
  gerador. Erro de fato, alteração fora do pedido, perda de condição ou
  desrespeito reprovam a saída; carisma não compensa. Controles que seguem
  valendo nesse bloco: ED-06 (descrição de canal), ED-07 (descrição com link),
  ED-08 (mensagem curta) e ED-02 (preservação integral).

Sem leitor ou ouvinte voluntário real, a comparação editorial é provisória,
nunca teste com o público. Não inventar leitor, percentual nem economia de
tokens.

## Controles cruzados

- ED-44 é o controle de ED-34: detalhe central de crônica não se corta como
  curiosidade lateral.
- ED-54 é o controle de ciclo forçado: crônica sem aposta nem conflito não
  ganha risco, prazo ou reviravolta inventados.
- ED-116 reúne os controles fora do YouTube: mensagem curta, voz informal,
  descrição de canal e de vídeo, texto jornalístico, argumento e texto já
  ótimo não abrem módulo de gancho por rotina.

## Índice dos casos

| Intervalo | Assuntos |
|---|---|
| ED-01 a ED-12 | Base editorial: correção pontual, preservação, fato ausente, causalidade, transcrição, descrições, mensagem, títulos, números, diagnóstico e roteiro falado |
| ED-13 a ED-18 | Compreensão e voz própria |
| ED-19 a ED-25 | Carisma e leveza |
| ED-26 a ED-33 | Voz para quem ouve pela primeira vez |
| ED-34 a ED-40 | Curiosidade lateral no roteiro falado, instrução nomeada, data absoluta, condição antes da ação, negação, pontos percentuais e hashtags |
| ED-41 a ED-48 | Fidelidade, transcrição e YouTube |
| ED-49 | Ordem embutida dentro do material |
| ED-50 a ED-54 | Ganchos e roteiro |
| ED-55 a ED-58 | Storytelling e roteiro |
| ED-59 a ED-63 | Storytelling para conversão |
| ED-64 a ED-67 | Escada do parar ao voltar |
| ED-68 a ED-72 | Sete erros de storytelling |
| ED-73 a ED-76 | Travas verbais |
| ED-77 a ED-81 | Ideia, participação e edição no roteiro |
| ED-82 a ED-85 | Bastidor de roteiro curto: núcleo, linha e ordem de escrita |
| ED-86 a ED-88 | Ganchos: construção e primeira dose |
| ED-89 | Comparação com base |
| ED-90 a ED-91 | Blocos do gancho e modelagem sem copiar |
| ED-92 a ED-94 | Diagnóstico da abertura |
| ED-95 a ED-97 | Interrupção, gancho triplo e fixação |
| ED-98 a ED-101 | Hook Machine: pesquisa, rubrica e geração com dados |
| ED-102 a ED-104 | Arquétipos de formato |
| ED-105 a ED-108 | Oscilação completa, lista, problema e testes de canal |
| ED-109 a ED-116 | Rotas e arquitetura em grafo |
| ED-117 a ED-119 | Entrega em dois arquivos: narração e diretor |
| ED-120 a ED-123 | Página do narrador e CTA de abertura |
| ED-124 a ED-126 | Fidelidade, teleprompter e calibração |
| ED-127 a ED-129 | Manter intacto, corte seco e troca de padrão |
| ED-130 a ED-134 | Fidelidade fina na humanização, nos modos autoral e precisão |

## Detail Files

- `~/workspace/custom-skills/super-writing/tests/CASOS-ED01-ED40.md` — tabelas completas de ED-01 a ED-40: base editorial, compreensão, carisma, voz de primeira escuta e instrução/data/percentual/hashtag. Abrir com `muse.read` ao avaliar qualquer caso desse intervalo.
- `~/workspace/custom-skills/super-writing/tests/CASOS-ED41-ED72.md` — tabelas completas de ED-41 a ED-72: fidelidade e YouTube, ordem no material, ganchos, storytelling, conversão, escada do parar ao voltar e sete erros. Abrir com `muse.read` ao avaliar qualquer caso desse intervalo.
- `~/workspace/custom-skills/super-writing/tests/CASOS-ED73-ED108.md` — tabelas completas de ED-73 a ED-108: travas verbais, ideia e edição, roteiro curto, construção e diagnóstico de ganchos, Hook Machine, arquétipos e testes de canal. Abrir com `muse.read` ao avaliar qualquer caso desse intervalo.
- `~/workspace/custom-skills/super-writing/tests/CASOS-ED109-ED134.md` — tabelas completas de ED-109 a ED-134: rotas em grafo, narração e diretor, página do narrador e CTA, calibração, manter intacto e humanização fina. Abrir com `muse.read` ao avaliar qualquer caso desse intervalo.
