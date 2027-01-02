"""First-In, First-Out page replacement."""

from collections.abc import Sequence
from time import perf_counter
from typing import Any

from .metrics import make_result, validate_input


def simulate_fifo(references: Sequence[int], frame_count: int) -> dict[str, Any]:
    """Simulate FIFO and return one snapshot per page request."""
    validate_input(references, frame_count)
    started = perf_counter()
    frames: list[int | None] = [None] * frame_count
    next_victim = 0
    trace: list[dict[str, Any]] = []

    for index, page in enumerate(references):
        replaced = None
        hit = page in frames
        if not hit:
            if None in frames:
                slot = frames.index(None)
                frames[slot] = page
            else:
                replaced = frames[next_victim]
                frames[next_victim] = page
                next_victim = (next_victim + 1) % frame_count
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
