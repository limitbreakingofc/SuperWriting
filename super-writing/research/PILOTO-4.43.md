# Como avaliamos a SuperWriting 4.43

Na rodada final, a IA preferiu a 4.43 em três dos seis pedidos. Nos outros três, houve empate. O resultado orientou a revisão das instruções. Ainda precisamos avaliar a compreensão com leitores e ouvintes reais.

## Método

Usamos a [4.42 sem exemplos](https://github.com/limitbreakingofc/SuperWriting/commit/64847e5) como referência. Em cada rodada, agentes separados receberam os mesmos seis pedidos e trabalharam com uma versão por agente. Outro agente avaliou os pares sem saber qual versão produziu cada resposta. A posição das versões variou entre os pares. O avaliador pôde declarar empate e justificar a escolha.

| Rodada | Preferiu a 4.42 | Preferiu a 4.43 | Empates |
| --- | ---: | ---: | ---: |
| Antes dos ajustes | 2 | 1 | 3 |
| Após os ajustes, com novos pedidos | 0 | 3 | 3 |

As rodadas usam pedidos e revisões diferentes. Cada linha tem sua própria base de comparação.

## O que aprendemos

Na primeira rodada, a 4.42 se saiu melhor no aviso e no documentário. Na versão em desenvolvimento, a data aparecia tarde e o roteiro demorava a mostrar o que estava em jogo. A 4.43 teve preferência no vídeo sobre pesquisa. Houve empate na correção pontual, no aviso de trânsito falado e na nota informativa.

Mudamos a orientação para aproximar público e prazo, separar a exceção e mostrar cedo a dificuldade concreta que move uma cena. Nas aberturas científicas, a fala identifica quem participou e o que foi medido. A conclusão mantém os limites da evidência.

Na segunda rodada, o avaliador preferiu a 4.43 no aviso de serviço, na apresentação de uma pesquisa em vídeo e no comunicado de rádio. Destacou a identificação do local de atendimento, a atribuição do achado aos participantes e a distinção entre o início do retorno de um serviço e sua normalização. Houve empate no documentário, na correção pontual e na notícia local. Na correção, as duas versões interpretaram da mesma forma uma palavra ambígua. O empate deixa em aberto a intenção do autor.

## Alcance e limites

- A escolha da skill inicial coincidiu com o gabarito em 41 de 41 pedidos. Essa verificação mede encaminhamento. A qualidade da resposta exige avaliação própria.
- Usamos voz sintética em português brasileiro para conferir a leitura de falas. O parecer comparativo veio de um modelo que recebeu os textos. A escuta técnica e a avaliação textual têm objetivos diferentes.
- A amostra é pequena. Há uma decisão de modelo por par. O teste não mede a retenção de um público, a resposta cerebral nem o efeito isolado de retirar os exemplos, ausentes nas duas versões.
- Para testar com pessoas, apresente cada versão a grupos distintos. Depois de uma leitura rápida ou uma única escuta, peça que recontem o fato, indiquem a ação e recuperem a condição decisiva. Em roteiros, confira também se distinguem a descoberta do que continua incerto. Registre perdas e inferências indevidas separadamente da preferência de estilo.

## Pesquisas que orientaram as decisões

A pesquisa sobre [linguagem simples em manchetes](https://doi.org/10.1126/sciadv.adn2555) orientou a revisão de títulos. Estudos sobre [curiosidade e memória](https://doi.org/10.1016/j.neuron.2014.08.060) e [percepção de eventos em narrativas](https://doi.org/10.1016/j.neuron.2017.06.041) motivaram a atenção às perguntas que surgem dos fatos e às mudanças de cena. Esses estudos não validam as skills nem determinam um intervalo ideal entre revelações.
