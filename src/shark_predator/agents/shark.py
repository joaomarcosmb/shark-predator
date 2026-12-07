"""Tubarão controlado pelo jogador e seus estados (padrão State)."""

from __future__ import annotations

import math
from abc import ABC, abstractmethod

from .. import config as C
from ..simulation.environment import Environment


class SharkState(ABC):
    top_speed: float

    @abstractmethod
    def on_input(self, sprinting: bool) -> SharkState: ...


class CruiseState(SharkState):
    top_speed = C.SHARK_CRUISE

    def on_input(self, sprinting: bool) -> SharkState:
        return SPRINT if sprinting else self


class SprintState(SharkState):
    top_speed = C.SHARK_SPRINT

    def on_input(self, sprinting: bool) -> SharkState:
        return self if sprinting else CRUISE


CRUISE = CruiseState()
SPRINT = SprintState()


class Shark:
    RADIUS = 12

    def __init__(self, env: Environment):
        self.env = env
        self.x, self.y = 200.0, C.H / 2
        self.vx = self.vy = 0.0
        self.angle = 0.0
        self.state: SharkState = CRUISE

    @property
    def speed(self) -> float:
        return math.hypot(self.vx, self.vy)

    def set_sprint(self, sprinting: bool) -> None:
        self.state = self.state.on_input(sprinting)

    def update(self, dt: float, tx: float, ty: float) -> None:
        dx, dy = tx - self.x, ty - self.y
        d = math.hypot(dx, dy)
        want = min(self.state.top_speed, d * 5.0)
        dvx = dx / d * want if d > 1 else 0.0
        dvy = dy / d * want if d > 1 else 0.0
        k = min(1.0, 7.0 * dt)
        self.vx += (dvx - self.vx) * k
        self.vy += (dvy - self.vy) * k
        self.x += self.vx * dt
        self.y += self.vy * dt
        _, _, hx, hy = self.env.push_out(self.x, self.y, self.RADIUS, 1.0)
        self.x = min(max(self.x + hx, 15), C.W - 15)
        self.y = min(max(self.y + hy, 15), C.H - 15)
        if self.speed > 20:
            self.angle = math.atan2(self.vy, self.vx)
