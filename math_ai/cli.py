from __future__ import annotations
import argparse
from typing import List, Tuple
from .dsl import parse_equations, signature_from_equations
from .learner import learn


def main() -> None:
	parser = argparse.ArgumentParser(description="Autonomous axiomatic learner (equational logic)")
	parser.add_argument("--axioms", required=True, help="Path to axioms .eqs file")
	parser.add_argument("--max-depth", type=int, default=3, help="Max term depth for conjecture enumeration")
	parser.add_argument("--max-steps", type=int, default=200, help="Max completion steps per attempt")
	parser.add_argument("--domain-max", type=int, default=3, help="Max finite domain size for countermodels")
	parser.add_argument("--limit", type=int, default=200, help="Max number of conjectures to attempt")
	args = parser.parse_args()

	with open(args.axioms, "r", encoding="utf-8") as f:
		text = f.read()
	equations = parse_equations(text)
	if not equations:
		raise SystemExit("No axioms found.")
	print(f"Loaded {len(equations)} axioms")
	signature = signature_from_equations(equations)
	print(f"Signature: {signature}")

	axioms_pairs: List[Tuple] = [(eq.left, eq.right) for eq in equations]
	result = learn(signature, axioms_pairs, max_depth=args.max_depth, max_steps=args.max_steps, domain_max=args.domain_max, limit=args.limit)

	print("\n=== Results ===")
	print(f"Proven: {len(result.proven)}")
	for l, r in result.proven:
		print(f"  {l.pretty()} = {r.pretty()}")
	print(f"Disproven: {len(result.disproven)}")
	for l, r, n in result.disproven:
		print(f"  NOT({l.pretty()} = {r.pretty()}) in domain size {n}")
	print(f"Unknown: {len(result.unknown)}")
	for l, r in result.unknown[:10]:
		print(f"  ? {l.pretty()} = {r.pretty()}")


if __name__ == "__main__":
	main()