import pygame as pg
import sys
from src.scenes import BaseScene
from settings import C_BG, C_TEXT_DARK, SCREEN_WIDTH, SCREEN_HEIGHT

class SceneMenu(BaseScene):
    ITEMS = ['Jogar', 'Instruções', 'Sair']

    def __init__(self, game):
        super().__init__(game)
        self.selected = 0 # índice do item selecionado pelo teclado
        self._build_rects()

    def _build_rects(self):
        # Calcula as áreas clicáveis de cada item do menu
        cx = SCREEN_WIDTH // 2
        start_y = SCREEN_HEIGHT // 2 - 20 # começa um pouco acima do centro
        spacing = 56
        self.item_rects = []
        for i, _ in enumerate(SceneMenu.ITEMS):
            surf = self.game.font_menu.render(self.ITEMS[i], True, C_TEXT_DARK)
            rect = surf.get_rect(center=(cx, start_y + i * spacing))
            self.item_rects.append(rect)

    def handle_events(self, events):
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_UP:
                    self.selected = (self.selected - 1) % len(self.ITEMS)
                elif event.key == pg.K_DOWN:
                    self.selected = (self.selected + 1) % len(self.ITEMS)
                elif event.key in (pg.K_RETURN, pg.K_SPACE):
                    self._activate(self.selected)

            elif event.type == pg.MOUSEMOTION:
                for i, rect in enumerate(self.item_rects):
                    if rect.collidepoint(event.pos):
                        self.selected = i

            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(self.item_rects):
                    if rect.collidepoint(event.pos):
                        self._activate(i)

    def _activate(self, index):
        from src.scenes.mode_select import SceneModeSelect
        from src.scenes.instructions import SceneInstructions
        if index == 0:
            self.game.change_scene(SceneModeSelect(self.game))
        elif index == 1:
            self.game.change_scene(SceneInstructions(self.game))
        elif index == 2:
            pg.quit()
            sys.exit()

    def update(self, dt):
        pass # menu não tem lógica de atualização

    def draw(self, screen):
        screen.fill(C_BG)

        # Título menu
        title_surf = self.game.font_title.render('Menu', True, C_TEXT_DARK)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 130))
        screen.blit(title_surf, title_rect)

        # Itens menu
        for i, label in enumerate(self.ITEMS):
            # Item selecionado fica com cor levemente diferente
            color = (100, 90, 200) if i == self.selected else C_TEXT_DARK
            surf = self.game.font_menu.render(label, True, color)
            screen.blit(surf, self.item_rects[i])