import pygame as pg
import math
from settings import (
    TILE_SIZE,
    C_P1, C_P1_BORDER, C_P2, C_P2_BORDER, C_KING_CROWN,
    PLAYER1, PLAYER2
)

class Piece:
    """
    Representa uma peça no tabuleiro.
    Atributos principais:
      - player: PLAYER1 ou PLAYER2
      - is_king: bool — True se a peça for uma dama
      - row, col: posição atual na grade
    """

    RADIUS = TILE_SIZE // 2 - 8   # raio do círculo (placeholder)

    def __init__(self, player: int, row: int, col: int):
        self.player  = player
        self.row     = row
        self.col     = col
        self.is_king = False
        self.alive   = True

        # Cores conforme o jogador
        if player == PLAYER1:
            self.color        = C_P1
            self.border_color = C_P1_BORDER
        else:
            self.color        = C_P2
            self.border_color = C_P2_BORDER

        # Posição pixel atual (usada durante animação de movimento)
        self._px: float = 0.0
        self._py: float = 0.0
        self._animating = False
        self._target_px: float = 0.0
        self._target_py: float = 0.0

    # ------------------------------------------------------------------ #
    #  Movimentação e Animação                                             #
    # ------------------------------------------------------------------ #

    def snap_to(self, board, row, col):
        # Teleporta instantaneamente para (row, col) — usado na inicialização
        self.row = row
        self.col = col
        cx, cy = board.tile_center(row, col)
        self._px = float(cx)
        self._py = float(cy)

    def move_to(self, board, row, col, animate=True):
        """
        Inicia o movimento para (row, col).
        Se animate=False, teleporta imediatamente.
        """
        self.row = row
        self.col = col
        cx, cy = board.tile_center(row, col)
        if animate:
            self._target_px = float(cx)
            self._target_py = float(cy)
            self._animating = True
        else:
            self._px = float(cx)
            self._py = float(cy)

    def promote(self):
        # Promove a pedra a dama
        self.is_king = True

    def update(self, dt, speed=6):
        """
        Atualiza a posição pixel da animação de deslizamento.
        speed: pixels por frame (independente de dt para simplicidade).
        """
        if not self._animating:
            return
        dx = self._target_px - self._px
        dy = self._target_py - self._py
        dist = math.hypot(dx, dy)
        if dist <= speed:
            self._px = self._target_px
            self._py = self._target_py
            self._animating = False
        else:
            self._px += (dx / dist) * speed
            self._py += (dy / dist) * speed

    @property
    def is_moving(self):
        return self._animating

    # ------------------------------------------------------------------ #
    #  Renderização (Placeholder)                                          #
    # ------------------------------------------------------------------ #

    def draw(self, screen: pg.Surface):
        """
        Desenha o placeholder do lanceiro:
        - Círculo colorido (corpo)
        - Borda mais escura
        - Se dama: estrela dourada no centro
        """
        cx = int(self._px)
        cy = int(self._py)
        r  = self.RADIUS

        # Sombra suave
        shadow_surf = pg.Surface((r * 2 + 8, r * 2 + 8), pg.SRCALPHA)
        pg.draw.circle(shadow_surf, (0, 0, 0, 60), (r + 4, r + 4), r)
        screen.blit(shadow_surf, (cx - r - 4 + 3, cy - r - 4 + 3))

        # Corpo
        pg.draw.circle(screen, self.color, (cx, cy), r)
        # Borda
        pg.draw.circle(screen, self.border_color, (cx, cy), r, 3)

        # Highlight interno (para dar volume)
        hl_surf = pg.Surface((r * 2, r * 2), pg.SRCALPHA)
        pg.draw.circle(hl_surf, (255, 255, 255, 50), (r - 6, r - 6), r // 2)
        screen.blit(hl_surf, (cx - r, cy - r))

        # Coroa (dama)
        if self.is_king:
            draw_star(screen, C_KING_CROWN, (cx, cy),
                      outer_radius=r // 2,
                      inner_radius=r // 4,
                      points=5)


# ------------------------------------------------------------------ #
#  Utilitário: desenhar estrela                                        #
# ------------------------------------------------------------------ #

def draw_star(surface, color, center, outer_radius, inner_radius, points=5):
    # Desenha uma estrela poligonal em 'center'
    cx, cy = center
    angle_step = math.pi / points
    coords = []
    for i in range(2 * points):
        r = outer_radius if i % 2 == 0 else inner_radius
        theta = math.radians(-90) + i * angle_step
        x = cx + r * math.cos(theta)
        y = cy + r * math.sin(theta)
        coords.append((x, y))
    if len(coords) >= 3:
        pg.draw.polygon(surface, color, coords)