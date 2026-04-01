import pygame as pg

# Janela
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
FPS = 60
TITLE = 'Tiny Checkers'

# Tabuleiro
BOARD_SIZE = 8 # 8X8 casas
BORDER_TILES = 1 # 1 tile de borda em cada lado
TILE_SIZE = 80 # pixels por tile
BOARD_OFFSET_X = (SCREEN_WIDTH - BOARD_SIZE * TILE_SIZE) // 2
BOARD_OFFSET_Y = (SCREEN_HEIGHT - BOARD_SIZE * TILE_SIZE) // 2

# Cores da Paleta
C_BG = (250, 248, 240) # fundo das telas de menu
C_DARK_TILE = (74, 124, 89) # tile escuro
C_LIGHT_TILE = (181, 201, 154) # tile claro
C_BORDER_TILE = (139, 105, 20) # borda do tabuleiro
C_TEXT_DARK = (139, 105, 20) # texto principal
C_TEXT_LIGHT = (250, 248, 240) # texto sobre fundo escuro

# Peças
C_P1 = (240, 234, 214) # jogador 1 (claro)
C_P1_BORDER = (139, 105, 20) # jogador 1 (borda)
C_P2 = (192, 57, 43) # jogador 2 (escuro)
C_P2_BORDER = (241, 196, 15) # jogador 2 (borda)
C_KING_CROWN = (241, 196, 15) # estrela/coroa da dama

# Highlights
C_MOVE_HINT = (255, 255, 0, 80) # movimentos possíveis
C_CAPT_HINT = (255, 80, 0, 120) # captura possível
C_SELECTED = (0, 220, 255) # peça selecionada

# Tipografia
FONT_TITLE_SIZE = 56
FONT_MENU_SIZE = 32
FONT_SMALL_SIZE = 20

# Jogadores
PLAYER1 = 1 # joga de baixo para cima
PLAYER2 = 2 # joga de cima para baixo

# Animação
ANIMATION_SPEED = 6 # pixels por frame