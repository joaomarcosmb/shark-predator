"""Peixe do cardume e seus estados comportamentais (padrão State)."""

from __future__ import annotations

import math
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass

from .. import config as C
from ..ai.flee_controller import FleeController
from .shark import Shark


@dataclass(slots=True)
class Threat:
    ux: float
    uy: float
    prox: float
    aggression: float


class FishState(ABC):
    @abstractmethod
    def next(self, threat: Threat) -> FishState: ...

    @abstractmethod
    def react(self, fish: Fish, threat: Threat, controller: FleeController) -> tuple[float, float]: ...

    @abstractmethod
    def update_fatigue(self, fish: Fish, dt: float) -> None: ...


class CalmState(FishState):
    def next(self, threat: Threat) -> FishState:
        return FLEEING if threat.prox < 1.0 else self

    def react(self, fish, threat, controller):
        fish.w, fish.speed_scale, fish.prox, fish.agress = 0.0, 1.0, 1.0, 0.0
        return 0.0, 0.0

    def update_fatigue(self, fish, dt):
        fish.recover(dt)


class FleeingState(FishState):
    PANIC_THRESHOLD = 0.9
    EDGE_FADE = 0.15

    def next(self, threat: Threat) -> FishState:
        return self if threat.prox < 1.0 else CALM

    def react(self, fish, threat, controller):
        out = controller.infer(threat.prox, fish.fatigue, threat.aggression)
        fade = min((1.0 - threat.prox) / self.EDGE_FADE, 1.0)
        fish.w = out["w_fuga"] * fade
        fish.speed_scale = 1.0 + (out["vel"] - 1.0) * fade
        fish.prox, fish.agress = threat.prox, threat.aggression
        return threat.ux * fish.w, threat.uy * fish.w

    def update_fatigue(self, fish, dt):
        if fish.w > self.PANIC_THRESHOLD:
            fish.fatigue = min(1.0, fish.fatigue + C.FATIGUE_GAIN * (fish.w / 3.0) * dt * 2)
        else:
            fish.recover(dt)


CALM = CalmState()
FLEEING = FleeingState()


class Fish:
    __slots__ = ("x", "y", "vx", "vy", "fatigue", "w", "speed_scale", "prox", "agress", "phase", "state")

    def __init__(self, x: float, y: float):
        a = random.uniform(0, math.tau)
        s = random.uniform(C.MIN_SPEED, C.BASE_MAX_SPEED)
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(a) * s, math.sin(a) * s
        self.fatigue = 0.0
        self.w = 0.0
        self.speed_scale = 1.0
        self.prox = 1.0
        self.agress = 0.0
        self.phase = random.uniform(0, math.tau)
        self.state: FishState = CALM

    def recover(self, dt: float) -> None:
        self.fatigue = max(0.0, self.fatigue - C.FATIGUE_RECOVERY * dt)

    def sense(self, shark: Shark) -> Threat:
        dx, dy = self.x - shark.x, self.y - shark.y
        d = math.hypot(dx, dy) or 1e-6
        ux, uy = dx / d, dy / d
        closing = shark.vx * ux + shark.vy * uy
        aggression = min(max(closing / C.SHARK_SPRINT, 0.0), 1.0)
        return Threat(ux, uy, d / C.SENSE_RADIUS, aggression)

    def flee_force(self, shark: Shark, controller: FleeController, dt: float) -> tuple[float, float]:
        threat = self.sense(shark)
        self.state = self.state.next(threat)
        force = self.state.react(self, threat, controller)
        self.state.update_fatigue(self, dt)
        return force

    def wander_force(self, index: int, dt: float) -> tuple[float, float]:
        self.phase += dt * 1.7
        return (
            math.cos(self.phase * 1.3 + index) * C.W_WANDER,
            math.sin(self.phase + index * 0.7) * C.W_WANDER,
        )

    def integrate(self, dt: float, ex: float, ey: float, hx: float, hy: float) -> None:
        self.vx += ex * C.ACCEL * dt
        self.vy += ey * C.ACCEL * dt
        sp = math.hypot(self.vx, self.vy)
        vmax = C.BASE_MAX_SPEED * self.speed_scale
        if sp > vmax:
            new = sp - (sp - vmax) * min(1.0, 6.0 * dt)
            self.vx *= new / sp
            self.vy *= new / sp
        elif 1e-6 < sp < C.MIN_SPEED:
            self.vx *= C.MIN_SPEED / sp
            self.vy *= C.MIN_SPEED / sp
        self.x = min(max(self.x + self.vx * dt + hx, 2), C.W - 2)
        self.y = min(max(self.y + self.vy * dt + hy, 2), C.H - 2)
