from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict
from z3 import (Solver, Tactic, And, Or, Not, ForAll, Implies, BoolRef, is_false,
                sat, unsat, unknown, set_param, simplify, substitute)


@dataclass
class ProofResult:
    status: str  # 'proved' | 'disproved' | 'unknown' | 'timeout'
    details: str
    model: Optional[dict] = None


def prove_or_disprove(axioms: List[BoolRef], conjecture: BoolRef, timeout_ms: int = 2000) -> ProofResult:
    """Attempt to prove (valid) or disprove (countermodel) using Z3.

    Prove: check unsat of axioms ∧ ¬conjecture
    Disprove: check sat of axioms ∧ ¬conjecture (same check; result sat gives countermodel)
    """
    s = Solver()
    s.set("timeout", timeout_ms)
    s.add(axioms)
    s.add(Not(conjecture))
    r = s.check()
    if r == unsat:
        return ProofResult(status="proved", details="Axioms entail conjecture.")
    if r == sat:
        m = s.model()
        try:
            # serialize model rudimentarily
            model_dict: Dict[str, str] = {}
            for d in m.decls():
                model_dict[d.name()] = str(m[d])
        except Exception:
            model_dict = {"repr": str(m)}
        return ProofResult(status="disproved", details="Countermodel found.", model=model_dict)
    return ProofResult(status="unknown", details="Solver returned unknown.")