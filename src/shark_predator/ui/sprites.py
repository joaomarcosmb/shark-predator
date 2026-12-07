"""Carregamento e cache de sprites."""

from __future__ import annotations

import math
from pathlib import Path

import pygame

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FISH_CELLS = [(0, 2), (0, 3)] + [(r, c) for r in (1, 2, 3) for c in range(4)]
FISH_SIZE = 24
SHARK_SCALE = 2
SHARK_FRAMES = 4
SHARK_ANGLES = 64
CORAL_COLS = (3, 4, 6, 8, 9, 11, 12)
ANGLE_STEPS = 32
PANIC_LEVELS = 4


def _load(path: Path) -> pygame.Surface:
    return pygame.image.load(str(path)).convert_alpha()


def _trim(surf: pygame.Surface) -> pygame.Surface:
    return surf.subsurface(surf.get_bounding_rect()).copy()


def _quantize(angle: float, steps: int) -> int:
    return round((-angle % math.tau) / math.tau * steps) % steps


class Sprites:
    def __init__(self):
        self.ok = True
        try:
            self._load_all()
        except (FileNotFoundError, pygame.error):
            self.ok = False
        self._fish_cache: dict[tuple[int, int, int, int], pygame.Surface] = {}
        self._shark_cache: dict[tuple[int, int], pygame.Surface] = {}

    def _load_all(self) -> None:
        self.fish_base = self._load_fish()
        self.shark_frames = self._load_shark()
        self.rock_imgs = [_trim(_load(ASSETS / "obstacles" / f"{n}.png")) for n in ("rock_a", "rock_b")]
        tiles = _load(ASSETS / "obstacles" / "underwater_tileset.png")
        self.coral_imgs = [_trim(tiles.subsurface((c * 16, 0, 16, 16)).copy()) for c in CORAL_COLS]

    @staticmethod
    def _load_fish() -> list[pygame.Surface]:
        sheet = _load(ASSETS / "fish" / "fishing_icons_sheet_32x32.png")
        fish = []
        for r, c in FISH_CELLS:
            s = _trim(sheet.subsurface((c * 32, r * 32, 32, 32)).copy())
            h = round(s.get_height() * FISH_SIZE / s.get_width())
            fish.append(pygame.transform.smoothscale(s, (FISH_SIZE, h)))
        return fish

    @staticmethod
    def _load_shark() -> list[pygame.Surface]:
        frames = []
        for i in range(SHARK_FRAMES):
            f = _load(ASSETS / "shark" / f"sawfish_{i}.png").subsurface((0, 12, 48, 24)).copy()
            frames.append(pygame.transform.scale(f, (48 * SHARK_SCALE, 24 * SHARK_SCALE)))
        return frames

    def fish(self, variant: int, angle: float, panic: float, fatigue: float) -> pygame.Surface:
        a = _quantize(angle, ANGLE_STEPS)
        p = min(int(panic * PANIC_LEVELS), PANIC_LEVELS - 1) if panic > 0.02 else 0
        t = min(int(fatigue * 3), 2)
        key = (variant, a, p, t)
        s = self._fish_cache.get(key)
        if s is None:
            s = self._tint(self.fish_base[variant % len(self.fish_base)].copy(), p, t)
            s = pygame.transform.rotate(s, a * 360.0 / ANGLE_STEPS)
            self._fish_cache[key] = s
        return s

    @staticmethod
    def _tint(s: pygame.Surface, panic: int, tired: int) -> pygame.Surface:
        if panic:
            s.fill((panic * 40, 0, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
            s.fill((255, 255 - panic * 28, 255 - panic * 28, 255), special_flags=pygame.BLEND_RGB_MULT)
        if tired:
            v = 255 - tired * 40
            s.fill((v, v, 255 - tired * 20, 255), special_flags=pygame.BLEND_RGB_MULT)
        return s

    def shark(self, frame: int, angle: float) -> pygame.Surface:
        a = _quantize(angle, SHARK_ANGLES)
        key = (frame % SHARK_FRAMES, a)
        s = self._shark_cache.get(key)
        if s is None:
            s = pygame.transform.rotate(self.shark_frames[key[0]], a * 360.0 / SHARK_ANGLES)
            self._shark_cache[key] = s
        return s

    def obstacle(self, radius: int, seed: int) -> pygame.Surface:
        d = int(radius * 2.3)
        size = d + 40
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx = cy = size // 2
        rock = pygame.transform.smoothscale(self.rock_imgs[seed % 2], (d, int(d * 0.8)))
        surf.blit(rock, rock.get_rect(center=(cx, cy + int(d * 0.1))))
        n = 4
        scale = max(2, round(radius / 14))
        for k in range(n):
            ang = seed * 1.3 + k * math.tau / n
            img = self.coral_imgs[(seed * 2 + k) % len(self.coral_imgs)]
            c = pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))
            ox = cx + math.cos(ang) * radius * 0.6
            oy = cy + math.sin(ang) * radius * 0.45 - c.get_height() * 0.2
            surf.blit(c, c.get_rect(center=(int(ox), int(oy))))
        return surf
