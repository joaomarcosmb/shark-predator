"""Mundo: ambiente, tubarão, cardume e fases da partida (padrão State)."""

from __future__ import annotations

import random
from abc import ABC, abstractmethod

from .. import config as C
from ..agents import Fish, Shark
from ..ai.flee_controller import FleeController
from .environment import Environment
from .flock import Flock


class Phase(ABC):
    @abstractmethod
    def tick(self, world: World, dt: float) -> Phase: ...

    banner: str | None = None


class PlayingPhase(Phase):
    def tick(self, world, dt):
        world.time += dt
        return WON if world.inside_count() >= C.WIN_FRACTION * world.n else self


class WonPhase(Phase):
    banner = "CARDUME SALVO!"

    def tick(self, world, dt):
        return self


PLAYING = PlayingPhase()
WON = WonPhase()


class World:
    def __init__(self, n_fish: int = C.N_FISH):
        self.n = n_fish
        self.env = Environment()
        self.controller = FleeController()
        self.flock = Flock()
        self.reset()

    @property
    def pair_checks(self) -> int:
        return self.flock.pair_checks

    @property
    def fuzzy_calls(self) -> int:
        return self.controller.calls

    @property
    def won(self) -> bool:
        return self.phase is WON

    def reset(self) -> None:
        self.shark = Shark(self.env)
        self.fish = [Fish(random.uniform(380, 700), random.uniform(250, 480)) for _ in range(self.n)]
        self.time = 0.0
        self.phase: Phase = PLAYING

    def inside_count(self) -> int:
        return sum(1 for f in self.fish if self.env.pen.contains(f.x, f.y))

    def update(self, dt: float, mouse: tuple[int, int]) -> None:
        self.shark.update(dt, *mouse)
        self._update_fish(dt)
        self.phase = self.phase.tick(self, dt)

    def _update_fish(self, dt: float) -> None:
        self.flock.rebuild(self.fish)
        self.controller.calls = 0
        for i, f in enumerate(self.fish):
            ex, ey = self.flock.force(i, self.fish)
            fx, fy = f.flee_force(self.shark, self.controller, dt)
            ofx, ofy, hx, hy = self.env.push_out(f.x, f.y, C.FISH_RADIUS, 32.0)
            bx, by = self.env.boundary_force(f.x, f.y)
            wx, wy = f.wander_force(i, dt)
            f.integrate(
                dt, ex + fx + ofx * C.W_OBSTACLE + bx + wx, ey + fy + ofy * C.W_OBSTACLE + by + wy, hx, hy
            )
