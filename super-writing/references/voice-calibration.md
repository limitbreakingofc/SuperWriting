# Calibrar a voz por gênero

Use ao montar um perfil com autorização ou levar a voz de uma pessoa para outro canal. Em correção pontual, preserve a frase e limite a intervenção ao pedido.

## Recolha somente o necessário

Prefira amostras escritas pela pessoa para o mesmo público. Se o autor pediu calibração e faltam dados, pergunte como costuma se dirigir ao leitor, que tom evita e em que ponto costuma discordar de outros autores da área. Aproveite notas e transcrições autorizadas.

Separe preferências confirmadas de hábitos observados. Registre perspectiva, público, formalidade, vocabulário, humor, ritmo, início e fecho apenas onde houver base. Uma expressão repetida no mesmo assunto pode pertencer ao tema. Procure recorrência em assuntos diferentes.

## Ajuste ao meio

| Destino | O que deve permanecer reconhecível |
| --- | --- |
| Conversa ou e-mail | Relação com o destinatário, abreviações naturais e intenção |
| Relatório ou proposta | Decisão, valores, escopo, prazos e condições |
| Documentação ou código | Termos, identificadores, parâmetros, ordem e efeito |
| Ensino ou pesquisa | Progressão do conhecido ao novo, método, evidência e limites |
| Campanha ou interface | Promessa, ação e vocabulário usado pelo público |
| Ensaio ou ficção | Ponto de vista, subtexto, ritmo, silêncio e detalhe relevante |

## Guarde o perfil com consentimento

Explique local, acesso e remoção. Salve fora da skill. Em `scripts/voice_profile.py`, use `criar` ou `atualizar`, confirme regras fixas antes de `promover` e confira o resultado com `prompt` ou `comparar`. Em repositório Git, exija `--confirmar-destino`. A opção `--sobrescrever` guarda uma cópia `.bak`.

A completude indica apenas quantas fontes há. Três ou mais dão cobertura alta, duas dão média e menos de duas dão baixa. Um campo vazio significa que a preferência é desconhecida.
