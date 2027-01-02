"""Optimal (MIN) page replacement."""

from collections.abc import Sequence
from time import perf_counter
from typing import Any

from .metrics import make_result, validate_input


def simulate_optimal(references: Sequence[int], frame_count: int) -> dict[str, Any]:
    """Simulate Optimal and return one snapshot per page request."""
    validate_input(references, frame_count)
    started = perf_counter()
    frames: list[int | None] = [None] * frame_count
    trace: list[dict[str, Any]] = []

    for index, page in enumerate(references):
        replaced = None
        hit = page in frames
        if not hit:
            if None in frames:
                frames[frames.index(None)] = page
            else:
                future = references[index + 1 :]
                residents = [resident for resident in frames if resident is not None]
                next_use = {
                    resident: (future.index(resident) if resident in future else len(future))
                    for resident in residents
                }
                victim = max(residents, key=next_use.__getitem__)
                slot = frames.index(victim)
                replaced = victim
                frames[slot] = page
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
