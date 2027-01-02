"""Least-Recently-Used page replacement."""

from collections.abc import Sequence
from time import perf_counter
from typing import Any

from .metrics import make_result, validate_input


def simulate_lru(references: Sequence[int], frame_count: int) -> dict[str, Any]:
    """Simulate LRU and return one snapshot per page request."""
    validate_input(references, frame_count)
    started = perf_counter()
    frames: list[int | None] = [None] * frame_count
    last_used: dict[int, int] = {}
    trace: list[dict[str, Any]] = []

    for index, page in enumerate(references):
        replaced = None
        hit = page in frames
        if not hit:
            if None in frames:
                frames[frames.index(None)] = page
            else:
                residents = [resident for resident in frames if resident is not None]
                victim = min(residents, key=last_used.__getitem__)
                slot = frames.index(victim)
                replaced = victim
                frames[slot] = page
        last_used[page] = index
        trace.append(
            {
                "step": index + 1,
                "page": page,
                "frames": frames.copy(),
                "hit": hit,
                "replaced": replaced,
            }
        )

    elapsed = perf_counter() - started
    return make_result(references, frames, trace, elapsed)
