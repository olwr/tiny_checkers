import pygame as pg
from src.scenes import BaseScene
from settings import C_BG, C_TEXT_DARK, SCREEN_WIDTH, SCREEN_HEIGHT

class SceneInstructions(BaseScene):
    # Texto de instruções — controles de teclado e mouse
    CONTROLS = [
        '=== MOUSE ===',
        'Clique na peça para selecioná-la',
        'Clique no tile destacado para mover',
        '',
        '=== TECLADO ===',
        '↑ ↓ ← →  Navegar entre peças',
        'ENTER     Selecionar / Confirmar',
        'ESC       Voltar ao menu',
        '',
        '=== REGRAS RÁPIDAS ===',
        'Captura obrigatória (Lei da Maioria)',
        'Pedra: move para frente 1 casa',
        'Dama: move livre na diagonal',
        'Pedra na 8ª linha = Dama',
    ]

    def __init__(self, game):
        super().__init__(game)

    def handle_events(self, events):
        for event in events:
            if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                self._voltar()
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                if self.btn_rect.collidepoint(event.pos):
                    self._voltar()

    def _voltar(self):
        from src.scenes.menu import SceneMenu
        self.game.change_scene(SceneMenu(self.game))

    def update(self, dt):
        pass

    def draw(self, screen):
        screen.fill(C_BG)

        # Título
        t = self.game.font_title.render('Instruções', True, C_TEXT_DARK)
        screen.blit(t, t.get_rect(center=(SCREEN_WIDTH // 2, 80)))

        # Caixa
        box_w, box_h = 480, 380
        box_x = (SCREEN_WIDTH - box_w) // 2
        box_y = 140
        pg.draw.rect(screen, (210, 210, 210), (box_x, box_y, box_w, box_h), border_radius=8)

        # Linhas de controle
        line_height = 24
        for i, line in enumerate(self.CONTROLS):
            color = (60, 56, 52) if not line.startswith("===") else (80, 60, 140)
            font = self.game.font_small
            surf = font.render(line, True, color)
            screen.blit(surf, (box_x + 20, box_y + 15 + i * line_height))

        # Botão voltar
        btn_surf = self.game.font_menu.render('Voltar', True, C_TEXT_DARK)
        self.btn_rect = btn_surf.get_rect(center=(SCREEN_WIDTH // 2, box_y + box_h + 50))
        screen.blit(btn_surf, self.btn_rect)