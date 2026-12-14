"""UDFs and custom aggregates for the peal book (pure Python, no table imports)."""

import pixeltable as pxt

STAGES = {
    5: 'Doubles', 6: 'Minor', 7: 'Triples', 8: 'Major', 9: 'Caters',
    10: 'Royal', 11: 'Cinques', 12: 'Maximus',
}

QUARTER_PEAL = 1250
FULL_PEAL = 5000


@pxt.udf
def stage_name(bells: int) -> str:
    """Change-ringing stage name for a number of working bells (8 -> Major)."""
    return STAGES.get(bells, f'{bells}-bell')


@pxt.uda
class peals_at_least(pxt.Aggregator):
    """Counts the performances with at least `threshold` changes (5000 = a full peal)."""

    def __init__(self, threshold: int = FULL_PEAL) -> None:
        self.threshold = threshold
        self.n = 0

    def update(self, changes: int) -> None:
        if changes >= self.threshold:
            self.n += 1

    def value(self) -> int:
        return self.n


@pxt.uda
class method_tally(pxt.Aggregator):
    """The methods rung, most-rung first, with their counts: [{'method': ..., 'n': ...}, ...]."""

    def __init__(self) -> None:
        self.counts: dict[str, int] = {}

    def update(self, method: str) -> None:
        self.counts[method] = self.counts.get(method, 0) + 1

    def value(self) -> pxt.Json:
        ranked = sorted(self.counts.items(), key=lambda kv: (-kv[1], kv[0]))
        return [{'method': m, 'n': n} for m, n in ranked]


@pxt.uda
class mean_pace(pxt.Aggregator):
    """Mean changes per minute over the performances that have a recorded duration."""

    def __init__(self) -> None:
        self.changes = 0
        self.minutes = 0.0

    def update(self, changes: int, duration_min: float) -> None:
        self.changes += changes
        self.minutes += duration_min

    def value(self) -> float | None:
        return round(self.changes / self.minutes, 2) if self.minutes > 0 else None
