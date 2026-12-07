"""Interface de informações na tela."""

from __future__ import annotations

import pygame

from .. import config as C
from ..agents import Fish
from ..simulation.world import World


class Hud:
    def __init__(self, screen: pygame.Surface, world: World):
        self.screen = screen
        self.world = world
        self.font = pygame.font.Font(None, 22)
        self.font_big = pygame.font.Font(None, 48)

    def draw(self, focus: Fish) -> None:
        self._draw_info()
        self._draw_focus_panel(focus)
        self._draw_banner()

    def _text(self, text: str, color, pos) -> None:
        self.screen.blit(self.font.render(text, True, color), pos)

    def _draw_info(self) -> None:
        w = self.world
        lines = [
            f"verif. de pares {w.pair_checks}   chamadas fuzzy {w.fuzzy_calls}",
            "Mouse: guiar | Botão/Espaço: sprint | R: reiniciar | G: grade | +/-: nº de peixes",
        ]
        for i, line in enumerate(lines):
            self._text(line, (230, 235, 245), (12, 10 + i * 20))

    def _bar(self, x, y, label, val, lo, hi, color, width=150) -> None:
        pygame.draw.rect(self.screen, (40, 50, 70), (x, y, width, 10))
        frac = min(max((val - lo) / (hi - lo), 0), 1)
        pygame.draw.rect(self.screen, color, (x, y, int(width * frac), 10))
        self._text(f"{label} {val:4.2f}", (225, 230, 240), (x + width + 8, y - 3))

    def _draw_focus_panel(self, focus: Fish) -> None:
        x0, y0 = 12, C.H - 150
        self._bar(x0, y0 + 26, "proximidade", focus.prox, 0, 1, (120, 200, 255))
        self._bar(x0, y0 + 44, "cansaço    ", focus.fatigue, 0, 1, (200, 160, 255))
        self._bar(x0, y0 + 62, "agressiv.  ", focus.agress, 0, 1, (255, 170, 90))
        self._bar(x0, y0 + 86, "w_fuga     ", focus.w, 0, 3, (255, 90, 70))
        self._bar(x0, y0 + 104, "vel. máx   ", focus.speed_scale, 0.6, 1.8, (110, 230, 140))

    def _draw_banner(self) -> None:
        banner = self.world.phase.banner
        if banner is None:
            return
        msg = self.font_big.render(f"{banner}  {self.world.time:.1f}s  — R reinicia", True, (255, 240, 150))
        self.screen.blit(msg, msg.get_rect(center=(C.W // 2, C.H // 2)))
