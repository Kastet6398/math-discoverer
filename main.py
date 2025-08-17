from __future__ import annotations
import argparse
from pathlib import Path
from typing import List

from axiomath.examples.groups import group_like_signature, group_like_axioms
from axiomath.conjecture import TermBuilder, universally_close
from axiomath.learner import Learner


def run_groups(args):
	U, consts, funs = group_like_signature()
	axioms = group_like_axioms(U, consts, funs)
	builder = TermBuilder(U=U, constants=consts, functions=funs)
	conjs = []
	for eq in builder.equalities(max_depth=args.depth, limit=args.max_conjectures):
		conjs.append(universally_close(eq, U))
	learner = Learner(axioms, out_path=Path("data/proofs.jsonl"))
	learner.try_conjectures(conjs[: args.steps], timeout_ms=int(args.time_per_proof * 1000))


def main():
	parser = argparse.ArgumentParser(description="Axiomath: autonomous math learner")
	parser.add_argument("--example", choices=["groups"], default="groups")
	parser.add_argument("--steps", type=int, default=100)
	parser.add_argument("--time-per-proof", type=float, default=2.0)
	parser.add_argument("--depth", type=int, default=2)
	parser.add_argument("--max-conjectures", type=int, default=5000)
	args = parser.parse_args()
	if args.example == "groups":
		run_groups(args)


if __name__ == "__main__":
	main()