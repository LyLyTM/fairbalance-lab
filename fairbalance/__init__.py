"""fairbalance-lab: exact small-scale analysis of fair balancing
under the doubling rule (arXiv:2612.34504, abstract-level reconstruction)."""

from .core import (  # noqa: F401
    anneal,
    census,
    compositions,
    distances_to_fair,
    edge_dynamics,
    fair_gcd,
    fair_odd_count,
    fair_states,
    fair_values,
    greedy,
    is_fair,
    l1_to_fair,
    moves,
    obstruction_decomposition,
    obstructions,
    odd_count,
    odd_part,
    predicted_feasible,
    prime_factors,
    random_composition,
    random_feasible_state,
    shortest_path,
    state_gcd,
    successors,
    trap_stats,
    universal_formula,
)

__version__ = "0.1.0"
