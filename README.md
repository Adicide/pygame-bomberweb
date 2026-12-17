# 💣 BomberWeb: O Bomberman de Infoweb no Pygame
Projeto da disciplina de Introdução à Lógica e Programação, focado em fazer um jogo estilo Bomberman no Pygame usando os conteúdos aprendidos ao longo do ano.
### *OBS: ESSE PROJETO NÃO É OFICIAL, APENAS SERVE COMO UM PROJETO ESCOLAR!!!*

## 🛠️ Contribuidores 
- Lucas Gabriel;
- Vitor Carvalho.

## 📦 Recursos que foram utilizados
- Python;
- Pygame-CE;
- Claude Code (dispondo do [FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi)), usado para refinação estratégica do código.

---

## 🎮 Modos de Jogo
- **1 Jogador vs Bots**: Você joga sozinho contra 3 bots controlados por inteligência artificial em uma batalha todos contra todos.
- **2 Jogadores (Modo Local)**: Modo multiplayer local para duas pessoas no mesmo computador. O Jogador 1 e o Jogador 2 se enfrentam junto com bots para completar a arena.
- **Modo Competição**: 4 jogadores avançam das semi-finais até a final, que irá determinar o grande vencedor. Também conta com disputa de 3º lugar.
- **Chefão**: Você precisa enfrentar o chefão! Escolha se fará isso sozinho, com mais 1 jogador ou também com bots.

## 👥 Personagens
O jogo conta com personagens inspirados em figuras de Infoweb:
1. **LG TV**
2. **Toguro**
3. **Renan**
4. **Azevedo**
5. **Minora**
6. **Silvia**
7. **Heytor Japão**
8. **Gilberto**
9. **Dani**
10. **Arthur**

*E muito mais!*

## 🗺️ Mapas
Existem 6 mapas temáticos com layouts e dinâmicas variadas:
1. **Clássico**: Layout tradicional estilo Bomberman com grade uniforme de blocos e paredes.
2. **Deserto**: Arena aberta com agrupamento de blocos e obstáculos estratégicos nas pontas.
3. **Labirinto**: Corredores fechados e passagens estreitas que exigem cautela.
4. **Gelo**: Paredes centrais e corredores amplos para fugas rápidas.
5. **Diamante**: Estrutura interna em formato de losango/diamante.
6. **Fortalezas**: Quatro fortificações nos cantos do mapa com caminhos centrais.

## 📖 Manual

### 🎯 Objetivo
Sobreviver na arena destruindo blocos com bombas, coletando power-ups e eliminando todos os oponentes (jogadores e bots) antes que eles te eliminem!

### 🕹️ Controles
- **Jogador 1 (Modo 1P e 2P)**:
  - **Movimentação**: Teclas `W`, `A`, `S`, `D` *(no modo 1P, as setas do teclado também funcionam)*
  - **Plantar Bomba**: Tecla `Espaço`
- **Jogador 2 (Modo Local 2P)**:
  - **Movimentação**: Setas direcionais (`▲`, `▼`, `◄`, `►`)
  - **Plantar Bomba**: Tecla `Enter`
- **Navegação de Menus**:
  - `Setas` ou `WASD` para navegar
  - `Enter` ou `Espaço` para selecionar/confirmar
  - `Esc` para voltar ao menu anterior ou sair

### 🎁 Power-ups (Itens Especiais)
Ao destruir blocos com bombas, você pode encontrar os seguintes power-ups:
- **R (Item Vermelho)**: Aumenta o alcance da explosão da bomba.
- **+ (Item Azul)**: Aumenta a quantidade máxima de bombas que você pode colocar simultaneamente.

### 💡 Dicas de Sobrevivência
- Cuidado para não se prender em becos sem saída ao colocar uma bomba!
- Fique atento ao tempo de detonação das bombas e à área da explosão para não sofrer dano do próprio fogo.
- No modo Chefão, não se aproxime muito dele para que você não seja derrotado!