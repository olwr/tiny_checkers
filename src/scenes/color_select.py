import pygame as pg
from src.scenes import BaseScene
from settings import C_BG, C_TEXT_DARK, C_P1, C_P2, SCREEN_WIDTH, SCREEN_HEIGHT

class SceneColorSelect(BaseScene):

    ITEMS = ['Cor 1 (Claro)', 'Cor 2 (Vermelho)', 'Voltar']

    def __init__(self, game, mode='cpu'):
        super().__init__(game)
        self.mode = mode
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
                elif event.key in (pg.K_RETURN, pg.K_SPACE):
                    self._activate(self.selected)
                elif event.key == pg.K_ESCAPE:
                    self._activate(2)

            elif event.type == pg.MOUSEMOTION:
                for i, r in enumerate(self.item_rects):
                    if r.collidepoint(event.pos):
                        self.selected = i

            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                for i, r in enumerate(self.item_rects):
                    if r.collidepoint(event.pos):
                        self._activate(i)

    def _activate(self, index):
        from src.scenes.gameplay import SceneGameplay
        from src.scenes.mode_select import SceneModeSelect
        if index == 0:
            # Jogador escolhe Cor 1 (PLAYER1); CPU é PLAYER2
            self.game.change_scene(SceneGameplay(self.game, 'cpu', 1, 1))
        elif index == 1:
            # Jogador escolhe Cor 2 (PLAYER2); CPU é PLAYER1
            self.game.change_scene(SceneGameplay(self.game, 'cpu', 2, 1))
        elif index == 2:
            self.game.change_scene(SceneModeSelect(self.game))

    def update(self, dt):
        pass

    def draw(self, screen):
        screen.fill(C_BG)
        t = self.game.font_title.render('Escolher cor', True, C_TEXT_DARK)
        screen.blit(t, t.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 130)))

        # Prévia das cores
        preview_y = SCREEN_HEIGHT // 2 - 70
        pg.draw.circle(screen, C_P1, (SCREEN_WIDTH // 2 - 90, preview_y), 18)
        pg.draw.circle(screen, C_P2, (SCREEN_WIDTH // 2 + 90, preview_y), 18)

        for i, label in enumerate(self.ITEMS):
            color = (100, 90, 200) if i == self.selected else C_TEXT_DARK
            surf = self.game.font_menu.render(label, True, color)
            screen.blit(surf, self.item_rects[i])