"""Sistema de inferência fuzzy de Mamdani (min / max / centroide)."""

from __future__ import annotations

from collections.abc import Callable

MF = Callable[[float], float]
Rule = tuple[list[tuple[str, str]], dict[str, str]]


def trap(a: float, b: float, c: float, d: float) -> MF:
    def mf(x: float) -> float:
        if x < a or x > d:
            return 0.0
        if x < b:
            return (x - a) / (b - a)
        if x <= c:
            return 1.0
        return (d - x) / (d - c)

    return mf


def tri(a: float, b: float, c: float) -> MF:
    return trap(a, b, b, c)


class Variable:
    def __init__(self, name: str, lo: float, hi: float, sets: dict[str, MF]):
        self.name, self.lo, self.hi, self.sets = name, lo, hi, sets

    def fuzzify(self, x: float) -> dict[str, float]:
        return {name: mf(x) for name, mf in self.sets.items()}


class Mamdani:
    def __init__(
        self, inputs: list[Variable], outputs: list[Variable], rules: list[Rule], resolution: int = 24
    ):
        self.inputs = {v.name: v for v in inputs}
        self.outputs = {v.name: v for v in outputs}
        self.rules = rules
        self.n = resolution
        self.xs: dict[str, list[float]] = {}
        self.out_mu: dict[tuple[str, str], list[float]] = {}
        for v in outputs:
            xs = [v.lo + (v.hi - v.lo) * i / (resolution - 1) for i in range(resolution)]
            self.xs[v.name] = xs
            for sname, mf in v.sets.items():
                self.out_mu[(v.name, sname)] = [mf(x) for x in xs]

    def infer(self, crisp: dict[str, float]) -> dict[str, float]:
        mu = {name: var.fuzzify(crisp[name]) for name, var in self.inputs.items()}
        aggregated = self._aggregate(mu)
        return {out: self._centroid(out, a) for out, a in aggregated.items()}

    def _aggregate(self, mu: dict[str, dict[str, float]]) -> dict[str, list[float]]:
        agg = {o: [0.0] * self.n for o in self.outputs}
        for antecedents, consequents in self.rules:
            strength = min(mu[v][s] for v, s in antecedents)
            if strength <= 0.0:
                continue
            for out, sname in consequents.items():
                table = self.out_mu[(out, sname)]
                a = agg[out]
                for i in range(self.n):
                    m = min(table[i], strength)
                    if m > a[i]:
                        a[i] = m
        return agg

    def _centroid(self, out: str, a: list[float]) -> float:
        den = sum(a)
        if den <= 1e-9:
            var = self.outputs[out]
            return 0.5 * (var.lo + var.hi)
        return sum(x * m for x, m in zip(self.xs[out], a, strict=True)) / den
