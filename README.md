# Axiomath: Autonomous Math Learner

A minimal research playground for autonomous mathematical discovery. Given a set of axioms (in Python using Z3), the system:

- Generates conjectures (universally quantified equalities) over a given signature
- Attempts to prove them from the axioms (via Z3: check unsat of axioms ∧ ¬conjecture)
- Attempts to disprove them by finding countermodels (sat of axioms ∧ ¬conjecture)
- Accumulates proven theorems to accelerate future proofs

This is a compact scaffold intended for experimentation, not a production-grade ATP.

## Quickstart

1) Install deps:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

2) Run the learner with an example (group-like axioms over an uninterpreted carrier):

```bash
python main.py --example groups --steps 100 --time-per-proof 2.0 --depth 2
```

Artifacts (proof attempts and results) are written to `data/proofs.jsonl`.

## Key Concepts

- Signature: Uninterpreted sort and function symbols (e.g., `e`, `inv`, `op`).
- Axioms: Z3 formulas universally quantifying the algebraic laws.
- Conjectures: Universally quantified equalities between terms constructed from variables and function symbols up to a bounded depth.
- Proof/Disproof: Z3 checks entailment or produces a countermodel.

## Notes

- Z3 is incomplete for first-order logic with quantifiers, but is powerful enough for many small goals.
- Depth and search parameters control difficulty and performance.
- Extend the system by adding new examples under `axiomath/examples/` or new conjecture generators.