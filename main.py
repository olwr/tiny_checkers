import pygame as pg
import sys
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from src.game import Game

def main():
    pg.init()
    pg.display.set_caption(TITLE)
    screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pg.time.Clock()

    game = Game(screen)

    while True:
        dt = clock.tick(FPS) # delta time em ms
        events = pg.event.get()

        for event in events:
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()

        game.handle_events(events)
        game.update(dt)
        game.draw()
        pg.display.flip()


if __name__ == '__main__':
    main()