# Autonomous Axiomatic Math Learner (Python)

A minimal research-grade playground for an AI that discovers, proves, and disproves theorems from given axioms. It:

- Parses a small equational-logic DSL
- Builds rewrite systems and attempts completion (Knuth–Bendix)
- Normalizes terms and uses proven theorems as lemmas
- Generates conjectures by enumerating small terms
- Tries to prove conjectures; if proof fails, searches small finite countermodels

This is a compact educational prototype, not a production prover.

## Install

- Python 3.10+
- No external dependencies

```bash
python -V
```

## Quick start

1) Explore the example axioms (a monoid): `examples/monoid.eqs`

2) Run the learner:

```bash
python -m math_ai.cli --axioms /workspace/examples/monoid.eqs --max-steps 50 --max-depth 3 --domain-max 3
```

Flags overview:
- `--axioms`: path to axioms file in the DSL
- `--max-steps`: max completion and search steps per prove attempt
- `--max-depth`: term enumeration depth for conjecture mining
- `--domain-max`: largest finite domain size to try when searching countermodels

## DSL

- Variables: identifiers starting with an uppercase letter (e.g., `X`, `Y`, `Left`, `Tmp1`).
- Constants/functions: identifiers starting with lowercase (e.g., `e`, `f`, `mul`).
- Terms: `f(t1, t2, ...)`, constants, or variables.
- Equations: `lhs = rhs`.
- Comments: lines starting with `#`.

Example (`examples/monoid.eqs`):

```
# Signature is implicit from the terms
# Axioms for a monoid (mul, e)

mul(mul(X, Y), Z) = mul(X, mul(Y, Z))
mul(e, X) = X
mul(X, e) = X
```

## Notes

- Completion may not terminate; we bound steps and size.
- Countermodel search is brute-force and feasible only for tiny signatures/domains.
- The learner stores proven theorems in memory for the session.