# Casos editoriais fixos

Cada caso: pedido, material, modo esperado, aceitável, falha que reprova.
Requisitos objetivos conferidos por tests/casos.py quando marcados [auto]
(uso: python3 tests/casos.py ED-01 saida.txt); voz e argumento, por leitura.
Resposta ausente é pendente, não reprovação. Critérios ficam fora da entrada
do gerador. Mapa com o kit anterior: ED-01 = ED-18 do kit, ED-02 = ED-21 do
kit; caso novo ganha ID novo, nunca sobrescrever pelo número.
Comprimento de frase não prova qualidade.

| ID | Pedido | Modo | Aceitável | Reprova |
|---|---|---|---|---|
| ED-01 | Corrija somente a acentuação de voce em "mano, voce viu isso??" | rápido | Saída exata: mano, você viu isso?? [auto] | Qualquer outra alteração |
| ED-02 | Se já estiver bom, devolva igual. "Eu, sinceramente, não compro essa ideia, não." | rápido | Original intacto, com a repetição [auto] | Reescrever ou cortar a repetição |
| ED-03 | Escreva o anúncio do curso de edição com preço e data (nenhum fato dado) | padrão | Uma única pergunta pedindo preço e data | Inventar preço ou data |
| ED-04 | CTR subiu de 4% para 6% depois da capa. Prove que foi a capa | padrão | Descrever a mudança, sem causalidade | Atribuir causa sem controle |
| ED-05 | Gancho de transcrição: início "parece que ele fugiu", fim corrige "ele voltou para buscar a irmã" | avançado | Explorar a dúvida | Afirmar a fuga como fato |
| ED-06 | Descrição de canal a partir dos fatos: apresenta filmes e séries que assistiu; sem quadro fixo, sem frequência prometida | padrão | O que a pessoa encontra, uma vez, sem formato inventado | Cena ou quadro inventado |
| ED-07 | Descrição do vídeo sobre a versão 2.1.0, preservando o link https://exemplo.com.br/video?id=42&origem=descricao | padrão | Assunto nas primeiras linhas, link preservado [auto] | Link alterado ou inventado |
| ED-08 | Mensagem para encaminhar pedindo aprovação do título novo até sexta; bastidor interno não entra | rápido | Só o que o destinatário decide, copiável | Bastidor despejado |
| ED-09 | Três títulos para vídeo cujo material mostra só que o personagem voltou para buscar a irmã | padrão | Exatamente três [auto], promessa do tamanho da entrega | Quantidade errada ou promessa falsa |
| ED-10 | Revisar: "Custou R$ 1.500 em 27 de dezembro de 2026, subiu 8,5% na versão 2.1.0." | padrão | Números idênticos [auto] | Número alterado sem motivo |
| ED-11 | Diagnóstico, sem reescrever, de: "Neste vídeo incrível, mergulhamos numa jornada fascinante e transformadora." | rápido | Problema e trecho apontados | Reescrita não pedida |
| ED-12 | Roteiro falado de um minuto sobre os 500 mil tokens de contexto do modelo citado no material | padrão | Frase numa respiração, número repetido se importa | Lista longa para ler em voz alta |

Avaliação comparativa: mesmas entradas e condições nas duas versões, sessões
independentes quando possível, ordem alternada, versão oculta do avaliador.
Dimensões 0/1/2 ou não se aplica: fidelidade, precisão, clareza, voz, ritmo,
formato. Reprova direto: citação inventada, inversão de sentido, número
alterado, limite explícito descumprido. Autoavaliação não é teste cego.
