"""Page replacement algorithms and shared metrics."""

from .fifo import simulate_fifo
from .lru import simulate_lru
from .optimal import simulate_optimal

ALGORITHMS = {
    "FIFO": simulate_fifo,
    "LRU": simulate_lru,
    "Optimal": simulate_optimal,
}

__all__ = ["ALGORITHMS", "simulate_fifo", "simulate_lru", "simulate_optimal"]
