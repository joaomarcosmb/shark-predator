"""Ambiente estático: rochas, cercado e limites da tela."""

from __future__ import annotations

import math

from .. import config as C

ROCKS = [(420, 200, 50), (520, 530, 60), (760, 340, 45), (300, 440, 40), (880, 110, 50), (880, 610, 55)]

Push = tuple[float, float, float, float]


def _surface_push(dx: float, dy: float, dist: float, gap: float, margin: float) -> Push:
    if gap >= margin:
        return 0.0, 0.0, 0.0, 0.0
    k = 1.0 - max(gap, 0.0) / margin
    fx, fy = dx / dist * k, dy / dist * k
    if gap < 0:
        return fx, fy, -dx / dist * gap, -dy / dist * gap
    return fx, fy, 0.0, 0.0


class Pen:
    def __init__(self):
        self.x, self.y, self.w, self.h = C.PEN
        t = C.PEN_WALL
        self.thickness = t
        self.walls = [
            (self.x, self.y, self.w, t),
            (self.x, self.y + self.h - t, self.w, t),
            (self.x + self.w - t, self.y, t, self.h),
            (self.x, self.y, t, C.GATE_Y0 - self.y),
            (self.x, C.GATE_Y1, t, self.y + self.h - C.GATE_Y1),
        ]

    def contains(self, x: float, y: float) -> bool:
        t = self.thickness
        return self.x + t < x < self.x + self.w - t and self.y + t < y < self.y + self.h - t


class Environment:
    def __init__(self):
        self.rocks = ROCKS
        self.pen = Pen()

    def push_out(self, x: float, y: float, r: float, margin: float) -> Push:
        """Retorna (fx, fy, hx, hy): repulsão suave (norma <= 1) e correção rígida."""
        fx = fy = hx = hy = 0.0
        for ox, oy, orad in self.rocks:
            dx, dy = x - ox, y - oy
            d = math.hypot(dx, dy) or 1e-6
            a, b, c, e = _surface_push(dx, dy, d, d - orad - r, margin)
            fx, fy, hx, hy = fx + a, fy + b, hx + c, hy + e
        for wall in self.pen.walls:
            a, b, c, e = self._wall_push(wall, x, y, r, margin)
            fx, fy, hx, hy = fx + a, fy + b, hx + c, hy + e
        return fx, fy, hx, hy

    @staticmethod
    def _wall_push(wall, x: float, y: float, r: float, margin: float) -> Push:
        rx, ry, rw, rh = wall
        cx = min(max(x, rx), rx + rw)
        cy = min(max(y, ry), ry + rh)
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy)
        if d < 1e-6:
            options = [(x - rx, -1, 0), (rx + rw - x, 1, 0), (y - ry, 0, -1), (ry + rh - y, 0, 1)]
            depth, nx, ny = min(options)
            return nx, ny, nx * (depth + r), ny * (depth + r)
        return _surface_push(dx, dy, d, d - r, margin)

    @staticmethod
    def boundary_force(x: float, y: float, margin: float = 40.0) -> tuple[float, float]:
        fx = fy = 0.0
        if x < margin:
            fx += (margin - x) / margin * C.W_WALL
        elif x > C.W - margin:
            fx -= (x - (C.W - margin)) / margin * C.W_WALL
        if y < margin:
            fy += (margin - y) / margin * C.W_WALL
        elif y > C.H - margin:
            fy -= (y - (C.H - margin)) / margin * C.W_WALL
        return fx, fy
