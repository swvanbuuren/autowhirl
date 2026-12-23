"""C++ model core of autowhirl (pybind11 module, see cpp/python/)."""

from collections.abc import Sequence

def ab_rhs(u: Sequence[float], par: Sequence[float]) -> list[float]:
    """Right-hand side of the AUTO 'ab' demo model, for tests."""
