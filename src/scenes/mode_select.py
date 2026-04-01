import pygame as pg
from src.scenes import BaseScene
from settings import C_BG, C_TEXT_DARK, SCREEN_WIDTH, SCREEN_HEIGHT

class SceneModeSelect(BaseScene):
    ITEMS = ['Jogador vs. CPU', 'Jogador vs. Jogador', 'Voltar']

    def __init__(self, game):
        super().__init__(game)
        self.selected = 0
        self._build_rects()

    def _build_rects(self):
        cx = SCREEN_WIDTH // 2
        start_y = SCREEN_HEIGHT // 2 - 20
        spacing = 56
        self.item_rects = []
        for i, label in enumerate(self.ITEMS):
            surf = self.game.font_menu.render(label, True, C_TEXT_DARK)
            rect = surf.get_rect(center=(cx, start_y + i * spacing))
            self.item_rects.append(rect)

    def handle_events(self, events):
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_UP:
                    self.selected = (self.selected - 1) % len(self.ITEMS)
                elif event.key == pg.K_DOWN:
                    self.selected = (self.selected + 1) % len(self.ITEMS)
                elif event.key in (pg.K_SPACE, pg.K_RETURN):
                    self._activate(self.selected)
                elif event.key == pg.K_ESCAPE:
                    self._activate(2) # voltar

            elif event.type == pg.MOUSEMOTION:
                for i, rect in enumerate(self.item_rects):
                    if rect.collidepoint(event.pos):
                        self.selected = i

            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(self.item_rects):
                    if rect.collidepoint(event.pos):
                        self._activate(i)

    def _activate(self, index):
        from src.scenes.color_select import SceneColorSelect
        from src.scenes.menu import SceneMenu
        from src.scenes.gameplay import SceneGameplay
        import random

        if index == 0:
            # vs. CPU: jogador escolher a cor
            self.game.change_scene(SceneColorSelect(self.game, 'cpu'))
        elif index == 1:
            # vs. Jogador: cor decidida aleatoriamente
            first = random.choice([1, 2])
            self.game.change_scene(SceneGameplay(self.game, 'pvp', first))
        elif index == 2:
            self.game.change_scene(SceneMenu(self.game))

    def update(self, dt):
        pass

    def draw(self, screen):
        screen.fill(C_BG)
        t = self.game.font_title.render('Modo', True, C_TEXT_DARK)
        screen.blit(t, t.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 130)))
        for i, label in enumerate(self.ITEMS):
            color = (100, 90, 200) if i == self.selected else C_TEXT_DARK
            surf = self.game.font_menu.render(label, True, color)
            screen.blit(surf, self.item_rects[i])