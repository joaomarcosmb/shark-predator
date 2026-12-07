"""Vizinhança do cardume: separação, alinhamento e coesão."""

from __future__ import annotations

from .. import config as C
from ..agents import Fish
from .spatial_hash import SpatialHash


class Flock:
    def __init__(self):
        self.grid = SpatialHash(C.PERCEPTION)
        self.pair_checks = 0
        self._perception2 = C.PERCEPTION**2
        self._separation2 = C.SEPARATION_RADIUS**2

    def rebuild(self, fish: list[Fish]) -> None:
        self.pair_checks = 0
        self.grid.clear()
        for i, f in enumerate(fish):
            self.grid.insert(i, f.x, f.y)

    def force(self, i: int, fish: list[Fish]) -> tuple[float, float]:
        f = fish[i]
        candidates = self.grid.query(f.x, f.y)
        sx = sy = ax = ay = cx = cy = 0.0
        count = 0
        for j in candidates:
            if j == i:
                continue
            self.pair_checks += 1
            o = fish[j]
            dx, dy = o.x - f.x, o.y - f.y
            d2 = dx * dx + dy * dy
            if d2 > self._perception2:
                continue
            count += 1
            ax += o.vx
            ay += o.vy
            cx += o.x
            cy += o.y
            if 1e-6 < d2 < self._separation2:
                sx -= dx / d2
                sy -= dy / d2

        ex = sx * C.SEPARATION_RADIUS * C.W_SEPARATION
        ey = sy * C.SEPARATION_RADIUS * C.W_SEPARATION
        if count:
            ex += (ax / count - f.vx) / C.BASE_MAX_SPEED * C.W_ALIGNMENT
            ey += (ay / count - f.vy) / C.BASE_MAX_SPEED * C.W_ALIGNMENT
            ex += (cx / count - f.x) / C.PERCEPTION * C.W_COHESION
            ey += (cy / count - f.y) / C.PERCEPTION * C.W_COHESION
        return ex, ey
