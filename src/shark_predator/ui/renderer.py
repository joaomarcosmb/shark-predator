"""Desenho do mundo."""

from __future__ import annotations

import math

import pygame

from .. import config as C
from ..agents import Fish
from ..simulation.world import World
from .sprites import Sprites

BG = (8, 28, 52)
CALM = (110, 205, 255)
PANIC = (255, 85, 55)
TIRED = (140, 140, 170)

SHARK_BODY = [
    (30, 0),
    (12, -8),
    (-12, -9),
    (-26, -3),
    (-36, -13),
    (-32, 0),
    (-36, 13),
    (-26, 3),
    (-12, 9),
    (12, 8),
]
SHARK_FIN = [(4, -8), (-6, -20), (-10, -8)]
FISH_SHAPE = [(6, 0), (-4, -3.2), (-2.5, 0), (-4, 3.2)]


def mix(a, b, t):
    t = min(max(t, 0.0), 1.0)
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rotate_points(points, ang, ox, oy):
    c, s = math.cos(ang), math.sin(ang)
    return [(ox + px * c - py * s, oy + px * s + py * c) for px, py in points]


class Renderer:
    def __init__(self, screen: pygame.Surface, sprites: Sprites, world: World):
        self.screen = screen
        self.sprites = sprites
        self.world = world
        self.show_grid = False
        self.obstacle_imgs = [
            sprites.obstacle(r, i) if sprites.ok else None for i, (_, _, r) in enumerate(world.env.rocks)
        ]

    def draw(self, focus: Fish, tick: float) -> None:
        self.screen.fill(BG)
        self._draw_pen()
        if self.show_grid:
            self._draw_grid()
        self._draw_obstacles()
        for i, f in enumerate(self.world.fish):
            self._draw_fish(i, f)
        self._draw_shark(tick)
        self._draw_focus(focus)

    def _draw_pen(self) -> None:
        pen = self.world.env.pen
        pygame.draw.rect(self.screen, (14, 60, 62), (pen.x, pen.y, pen.w, pen.h))

    def _draw_grid(self) -> None:
        step = int(C.PERCEPTION)
        for x in range(0, C.W, step):
            pygame.draw.line(self.screen, (18, 44, 74), (x, 0), (x, C.H))
        for y in range(0, C.H, step):
            pygame.draw.line(self.screen, (18, 44, 74), (0, y), (C.W, y))

    def _draw_obstacles(self) -> None:
        env = self.world.env
        for (x, y, r), img in zip(env.rocks, self.obstacle_imgs, strict=True):
            if img is not None:
                self.screen.blit(img, img.get_rect(center=(x, y)))
            else:
                pygame.draw.circle(self.screen, (78, 84, 96), (x, y), r)
                pygame.draw.circle(self.screen, (104, 110, 122), (x, y), r, 3)
        for wall in env.pen.walls:
            pygame.draw.rect(self.screen, (220, 200, 140), wall)

    def _draw_fish(self, index: int, f: Fish) -> None:
        ang = math.atan2(f.vy, f.vx)
        if self.sprites.ok:
            img = self.sprites.fish(index, ang, f.w / 3.0, f.fatigue)
            self.screen.blit(img, img.get_rect(center=(int(f.x), int(f.y))))
        else:
            col = mix(mix(CALM, PANIC, f.w / 3.0), TIRED, f.fatigue * 0.55)
            pygame.draw.polygon(self.screen, col, rotate_points(FISH_SHAPE, ang, f.x, f.y))

    def _draw_shark(self, tick: float) -> None:
        s = self.world.shark
        pygame.draw.circle(self.screen, (30, 60, 100), (int(s.x), int(s.y)), int(C.SENSE_RADIUS), 1)
        if self.sprites.ok:
            img = self.sprites.shark(int(tick * (4 + s.speed / 40)), s.angle)
            self.screen.blit(img, img.get_rect(center=(int(s.x), int(s.y))))
        else:
            pygame.draw.polygon(self.screen, (120, 130, 145), rotate_points(SHARK_BODY, s.angle, s.x, s.y))
            pygame.draw.polygon(self.screen, (90, 100, 115), rotate_points(SHARK_FIN, s.angle, s.x, s.y))

    def _draw_focus(self, focus: Fish) -> None:
        s = self.world.shark
        pygame.draw.circle(self.screen, (255, 255, 120), (int(focus.x), int(focus.y)), 10, 1)
        pygame.draw.line(self.screen, (255, 255, 120), (focus.x, focus.y), (s.x, s.y), 1)
