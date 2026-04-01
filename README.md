# Tiny Checkers ♕

![Static Badge](https://img.shields.io/badge/lang.%20-%20python%20-%20steelblue?style=plastic&logo=python&labelColor=%23131313)
![Static Badge](https://img.shields.io/badge/lib.%20-%20pygame--ce%20-%20darkslateblue?style=plastic&logo=python&logoColor=gold&labelColor=%23131313)
![Static Badge](https://img.shields.io/badge/ide.%20-%20pycharm%20-%20seagreen?style=plastic&logo=pycharm&labelColor=%23131313)

> **[ ⛃⛂ Importante ⛀⛁]**
>
> **Caminho para o executável: ./dist/main.exe**
> 
> [Repositório Github](https://github.com/olwr/tiny_checkers)

Tiny Checkers tem como premissa ser um jogo de damas isométrico onde as peças são lanceiros e, ao invés da peça pular/"comer" outra, o lanceiro ataca o outro para tirá-lo do tabuleiro. Na demo, infelizmente, não deu tempo de implementar essa parte visual do jogo, tendo no seu lugar peças provisórias, mas os assets e as suas animações futuras já estão inclusos no diretório do projeto.

O jogo conta com 2 modos:
- Jogador vs. CPU
- Jogador vs. Jogador (mp local)

A IA usada para CPU é baseada em Minimax + Alpha-Beta Pruning. Essa abordagem foi escolhida por ser uma as abordagens mais clássicas e eficientes para criar um jogador artificial (CPU) em jogos de tabuleiro do gênero, como xadrez e a própria damas. O Minimax por ser um algoritmo de decisão usado em jogos dois‑jogadores, soma‑zero e com informações perfeitas, e a poda Alpha‑Beta por ser uma otimização do Minimax que elimina ramos da árvore que não influenciam na decisão final, sem perda de exatidão.

De forma resumida, o Minimax é a base do "cérebro" da CPU que escolhe a jogada que maximiza a chance de vitória e o Alpha-Beta Pruning otimiza este algoritmo.

Exemplo simplificado do fluxo:
- Estado inicial (turno da IA).
- Gera todos os movimentos da IA (MAX).
- Para cada movimento, aplica‑se a busca com Alpha‑Beta:
  - Se profundidade atingir 0 ou o jogo acabou, retorna o valor da função de avaliação.
  - Senão, gera os movimentos do adversário (MIN) e chama recursivamente alternando MAX/MIN, atualizando α e β.
- O movimento com o maior valor (α final) é escolhido.

Os assets foram adquiridos de forma gratuita no itch.io:
- [Tiny Swords](https://pixelfrog-assets.itch.io/tiny-swords)
- [Pixel Isometric Tiles](https://scrabling.itch.io/pixel-isometric-tiles)

