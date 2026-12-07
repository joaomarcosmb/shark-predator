"""Controlador fuzzy de fuga: (proximidade, fadiga, agressividade) -> (w_fuga, vel)."""

from __future__ import annotations

from .fuzzy import Mamdani, Variable, trap, tri


class FleeController:
    def __init__(self):
        self.engine = self._build()
        self.calls = 0

    def infer(self, prox: float, fatigue: float, aggression: float) -> dict[str, float]:
        self.calls += 1
        return self.engine.infer({"prox": prox, "fadiga": fatigue, "agress": aggression})

    @staticmethod
    def _build() -> Mamdani:
        proximity = Variable(
            "prox",
            0,
            1,
            {
                "perto": trap(0.0, 0.0, 0.18, 0.45),
                "medio": tri(0.2, 0.5, 0.8),
                "longe": trap(0.55, 0.85, 1.0, 1.0),
            },
        )
        fatigue = Variable(
            "fadiga",
            0,
            1,
            {
                "descansado": trap(0.0, 0.0, 0.25, 0.55),
                "moderado": tri(0.25, 0.5, 0.75),
                "cansado": trap(0.5, 0.8, 1.0, 1.0),
            },
        )
        aggression = Variable(
            "agress",
            0,
            1,
            {
                "calma": trap(0.0, 0.0, 0.2, 0.55),
                "agressiva": trap(0.3, 0.7, 1.0, 1.0),
            },
        )
        w_flee = Variable(
            "w_fuga",
            0,
            3,
            {
                "nula": trap(0.0, 0.0, 0.05, 0.4),
                "baixa": tri(0.2, 0.7, 1.3),
                "media": tri(0.9, 1.6, 2.3),
                "alta": trap(1.9, 2.5, 3.0, 3.0),
            },
        )
        speed = Variable(
            "vel",
            0.6,
            1.8,
            {
                "lenta": trap(0.6, 0.6, 0.75, 1.05),
                "normal": tri(0.85, 1.05, 1.35),
                "rapida": trap(1.2, 1.6, 1.8, 1.8),
            },
        )
        rules = [
            ([("prox", "perto"), ("fadiga", "descansado")], {"w_fuga": "alta", "vel": "rapida"}),
            ([("prox", "perto"), ("fadiga", "moderado")], {"w_fuga": "alta", "vel": "normal"}),
            ([("prox", "perto"), ("fadiga", "cansado")], {"w_fuga": "alta", "vel": "lenta"}),
            ([("prox", "medio"), ("fadiga", "descansado")], {"w_fuga": "media", "vel": "normal"}),
            ([("prox", "medio"), ("fadiga", "moderado")], {"w_fuga": "media", "vel": "normal"}),
            ([("prox", "medio"), ("fadiga", "cansado")], {"w_fuga": "baixa", "vel": "lenta"}),
            ([("prox", "longe")], {"w_fuga": "nula", "vel": "normal"}),
            ([("prox", "longe"), ("fadiga", "cansado")], {"w_fuga": "nula", "vel": "lenta"}),
            ([("prox", "perto"), ("agress", "agressiva")], {"w_fuga": "alta", "vel": "rapida"}),
            ([("prox", "medio"), ("agress", "agressiva")], {"w_fuga": "alta", "vel": "rapida"}),
            ([("prox", "longe"), ("agress", "agressiva")], {"w_fuga": "baixa", "vel": "normal"}),
            ([("prox", "medio"), ("agress", "calma")], {"w_fuga": "baixa", "vel": "normal"}),
        ]
        return Mamdani([proximity, fatigue, aggression], [w_flee, speed], rules)
