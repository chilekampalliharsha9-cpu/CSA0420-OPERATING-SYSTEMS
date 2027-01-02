"""Shared validation and performance metrics for page simulations."""

from collections.abc import Callable, Sequence
from typing import Any


def validate_input(references: Sequence[int], frame_count: int) -> None:
    """Raise ValueError when a reference string or frame count is invalid."""
    if not references:
        raise ValueError("Enter at least one page reference.")
    if isinstance(frame_count, bool) or not isinstance(frame_count, int) or frame_count < 1:
        raise ValueError("Frame count must be a positive integer.")
    if any(isinstance(page, bool) or not isinstance(page, int) or page < 0 for page in references):
        raise ValueError("Page references must be non-negative integers.")


def make_result(
    references: Sequence[int],
    frames: list[int | None],
    trace: list[dict[str, Any]],
    elapsed: float,
) -> dict[str, Any]:
    """Build a consistent result object from an algorithm's trace."""
    requests = len(references)
    faults = sum(not step["hit"] for step in trace)
    hits = requests - faults
    return {
        "references": list(references),
        "frame_count": len(frames),
        "trace": trace,
        "total_requests": requests,
        "page_faults": faults,
        "page_hits": hits,
        "page_fault_rate": faults / requests * 100 if requests else 0.0,
        "page_hit_ratio": hits / requests * 100 if requests else 0.0,
        "execution_time_ms": elapsed * 1000,
    }


def run_algorithm(
    algorithm: Callable[[Sequence[int], int], dict[str, Any]],
    references: Sequence[int],
    frame_count: int,
) -> dict[str, Any]:
    """Run a single algorithm and attach its name-independent metrics."""
    return algorithm(references, frame_count)


def comparison_rows(results: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Return results in a table-friendly shape."""
    return [
        {
            "Algorithm": name,
            "Page Faults": result["page_faults"],
            "Page Hits": result["page_hits"],
            "Fault Rate (%)": round(result["page_fault_rate"], 2),
            "Hit Ratio (%)": round(result["page_hit_ratio"], 2),
            "Execution Time (ms)": round(result["execution_time_ms"], 4),
        }
        for name, result in results.items()
    ]
