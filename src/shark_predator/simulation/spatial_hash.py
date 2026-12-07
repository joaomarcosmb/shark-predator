"""Spatial hash grid: consulta de vizinhos em O(1) esperado por agente."""

from __future__ import annotations


class SpatialHash:
    def __init__(self, cell: float):
        self.cell = cell
        self.inv = 1.0 / cell
        self.cells: dict[tuple[int, int], list[int]] = {}

    def clear(self) -> None:
        self.cells.clear()

    def insert(self, idx: int, x: float, y: float) -> None:
        key = (int(x * self.inv // 1), int(y * self.inv // 1))
        bucket = self.cells.get(key)
        if bucket is None:
            self.cells[key] = [idx]
        else:
            bucket.append(idx)

    def query(self, x: float, y: float) -> list[int]:
        cx = int(x * self.inv // 1)
        cy = int(y * self.inv // 1)
        out: list[int] = []
        get = self.cells.get
        for i in (cx - 1, cx, cx + 1):
            for j in (cy - 1, cy, cy + 1):
                bucket = get((i, j))
                if bucket:
                    out.extend(bucket)
        return out
