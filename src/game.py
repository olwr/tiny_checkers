import pygame as pg
from src.scenes.menu import SceneMenu

class Game:
    """
        Orquestrador central. Mantém a cena atual e a troca quando necessário.
        Cada cena recebe uma referência ao 'game' para poder solicitar mudança de cena.
    """
    def __init__(self, screen: pg.Surface):
        self.screen = screen
        self._load_fonts()
        self.current_scene = SceneMenu(self)

    def _load_fonts(self):
        # Carrega (ou cria via SysFont) as fontes usadas em todo o jogo
        from settings import FONT_TITLE_SIZE, FONT_MENU_SIZE, FONT_SMALL_SIZE
        # Tenta uma fonte pixel-art do sistema; fallback para monospace
        try:
            self.font_title = pg.font.SysFont("couriernew", FONT_TITLE_SIZE,  bold=True)
            self.font_menu = pg.font.SysFont("couriernew", FONT_MENU_SIZE,  bold=True)
            self.font_small = pg.font.SysFont("couriernew", FONT_SMALL_SIZE,  bold=True)
        except Exception:
            self.font_title = pg.font.Font(None, FONT_TITLE_SIZE)
            self.font_menu = pg.font.Font(None, FONT_MENU_SIZE)
            self.font_small = pg.font.Font(None, FONT_SMALL_SIZE)

    def change_scene(self, new_scene):
        # Substitui a cena atual pela nova cena passada como argumento
        self.current_scene = new_scene

    def handle_events(self, events):
        self.current_scene.handle_events(events)

    def update(self, dt):
        self.current_scene.update(dt)

    def draw(self):
        self.current_scene.draw(self.screen)