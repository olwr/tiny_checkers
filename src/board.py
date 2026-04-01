import pygame as pg
from settings import (
    TILE_SIZE, BOARD_SIZE, BOARD_OFFSET_X, BOARD_OFFSET_Y,
    C_DARK_TILE, C_LIGHT_TILE, C_BORDER_TILE,
    C_MOVE_HINT, C_CAPT_HINT, C_SELECTED,
    SCREEN_WIDTH, SCREEN_HEIGHT
)

class Board:
    """
    Responsável por:
    - Converter entre coordenadas de grade (row, col) e coordenadas de tela (px, py)
    - Renderizar tiles, borda e overlays
    """

    def __init__(self):
        # Superfície de highlight (transparência)
        self.hint_surf_move = pg.Surface((TILE_SIZE, TILE_SIZE), pg.SRCALPHA)
        self.hint_surf_move.fill(C_MOVE_HINT)

        self.hint_surf_capt = pg.Surface((TILE_SIZE, TILE_SIZE), pg.SRCALPHA)
        self.hint_surf_capt.fill(C_CAPT_HINT)

    # ------------------------------------------------------------------ #
    #  Conversão de coordenadas                                            #
    # ------------------------------------------------------------------ #

    def grid_to_screen(self, row: int, col: int) -> tuple[int, int]:
        # Retorna o canto superior esquerdo do tile (row, col) em pixels
        x = BOARD_OFFSET_X + col * TILE_SIZE
        y = BOARD_OFFSET_Y + row * TILE_SIZE
        return x, y

    def screen_to_grid(self, px: int, py: int) -> tuple[int, int] | None:
        """
        Converte coordenadas de tela para (row, col).
        Retorna None se o clique estiver fora do tabuleiro.
        """
        col = (px - BOARD_OFFSET_X) // TILE_SIZE
        row = (py - BOARD_OFFSET_Y) // TILE_SIZE
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return row, col
        return None

    def tile_center(self, row: int, col: int) -> tuple[int, int]:
        # Retorna o centro do tile em pixels
        x, y = self.grid_to_screen(row, col)
        return x + TILE_SIZE // 2, y + TILE_SIZE // 2

    def is_playable(self, row: int, col: int) -> bool:
        # Casas jogáveis são as escuras: (row + col) % 2 == 1
        return (row + col) % 2 == 1

    # ------------------------------------------------------------------ #
    #  Renderização                                                         #
    # ------------------------------------------------------------------ #

    def draw(self, screen: pg.Surface,
             move_hints: list = None,
             capture_hints: list = None,
             selected_pos: tuple = None):
        """
        Desenha:
        1. Fundo de 'madeira' (borda)
        2. Tiles do tabuleiro 8x8
        3. Overlays de jogadas possíveis
        4. Marcador da peça selecionada
        """
        # 1. Preenche tudo com a cor de borda
        bx = BOARD_OFFSET_X - TILE_SIZE
        by = BOARD_OFFSET_Y - TILE_SIZE
        bw = BOARD_SIZE * TILE_SIZE + 2 * TILE_SIZE
        bh = BOARD_SIZE * TILE_SIZE + 2 * TILE_SIZE
        pg.draw.rect(screen, C_BORDER_TILE, (bx, by, bw, bh))

        # 2. Tiles 8x8
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x, y = self.grid_to_screen(row, col)
                color = C_DARK_TILE if self.is_playable(row, col) else C_LIGHT_TILE
                pg.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE))

        # 3. Overlays de movimentos possíveis
        if move_hints:
            for (r, c) in move_hints:
                x, y = self.grid_to_screen(r, c)
                screen.blit(self.hint_surf_move, (x, y))

        if capture_hints:
            for (r, c) in capture_hints:
                x, y = self.grid_to_screen(r, c)
                screen.blit(self.hint_surf_capt, (x, y))

        # 4. Marcador da peça selecionada
        if selected_pos:
            r, c = selected_pos
            x, y = self.grid_to_screen(r, c)
            pg.draw.rect(screen, C_SELECTED, (x, y, TILE_SIZE, TILE_SIZE), 4)

        # Coordenadas alfanuméricas (A-H, 1-8) na borda
        self._draw_coordinates(screen)

    def _draw_coordinates(self, screen):
        # Exibe letras (A-H) e números (1-8) na borda do tabuleiro
        import pygame.font
        font = pygame.font.SysFont('couriernew', 16)
        letters = 'ABCDEFGH'
        for col in range(BOARD_SIZE):
            x, _ = self.grid_to_screen(BOARD_SIZE, col)  # uma linha abaixo
            surf = font.render(letters[col], True, (240, 234, 214))
            screen.blit(surf, (x + TILE_SIZE // 2 - 5,
                               BOARD_OFFSET_Y + BOARD_SIZE * TILE_SIZE + 8))
        for row in range(BOARD_SIZE):
            _, y = self.grid_to_screen(row, -1)   # uma coluna à esquerda
            number = str(BOARD_SIZE - row)
            surf = font.render(number, True, (240, 234, 214))
            screen.blit(surf, (BOARD_OFFSET_X - 22,
                               y + TILE_SIZE // 2 - 8))