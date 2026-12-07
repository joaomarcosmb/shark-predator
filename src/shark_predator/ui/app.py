"""Loop principal e entrada."""

from __future__ import annotations

import time

import pygame

from .. import config as C
from ..simulation.world import World
from .hud import Hud
from .renderer import Renderer
from .sprites import Sprites


class Game:
    FISH_STEP = 50
    FISH_RANGE = (50, 1000)

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((C.W, C.H))
        pygame.display.set_caption("Cardume em Fuga — protótipo")
        self.clock = pygame.time.Clock()
        self.world = World()
        self.renderer = Renderer(self.screen, Sprites(), self.world)
        self.hud = Hud(self.screen, self.world)
        self.running = True
        self.tick = 0.0
        self.update_ms = 0.0

    def run(self) -> None:
        while self.running:
            dt = min(self.clock.tick(C.FPS) / 1000.0, 1 / 30)
            self._handle_events()
            self._update(dt)
            self._render()
        pygame.quit()

    def _handle_events(self) -> None:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                self.running = False
            elif e.type == pygame.KEYDOWN:
                self._on_key(e.key)

    def _on_key(self, key: int) -> None:
        world = self.world
        if key in (pygame.K_ESCAPE, pygame.K_q):
            self.running = False
        elif key == pygame.K_r:
            world.reset()
        elif key == pygame.K_g:
            self.renderer.show_grid = not self.renderer.show_grid
        elif key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
            self._resize_school(self.FISH_STEP)
        elif key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self._resize_school(-self.FISH_STEP)

    def _resize_school(self, delta: int) -> None:
        lo, hi = self.FISH_RANGE
        self.world.n = min(max(self.world.n + delta, lo), hi)
        self.world.reset()

    def _update(self, dt: float) -> None:
        sprinting = pygame.mouse.get_pressed()[0] or pygame.key.get_pressed()[pygame.K_SPACE]
        self.world.shark.set_sprint(bool(sprinting))
        t0 = time.perf_counter()
        self.world.update(dt, pygame.mouse.get_pos())
        self.update_ms += ((time.perf_counter() - t0) * 1000 - self.update_ms) * 0.1
        self.tick += dt

    def _render(self) -> None:
        shark = self.world.shark
        focus = min(self.world.fish, key=lambda f: (f.x - shark.x) ** 2 + (f.y - shark.y) ** 2)
        self.renderer.draw(focus, self.tick)
        self.hud.draw(focus)
        pygame.display.flip()


def run() -> None:
    Game().run()
