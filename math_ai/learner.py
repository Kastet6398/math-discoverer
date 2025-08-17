from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Tuple, Iterable, Optional, Set
from .term import Term, Var, Fun
from .dsl import Equation
from .rewrite import Rule, normalize, completion
from .model_finder import find_countermodel


def enumerate_terms(signature: Dict[str, int], variables: List[str], max_depth: int) -> Iterable[Term]:
	"""Enumerate terms up to max_depth using given signature and variables."""
	consts = [sym for sym, ar in signature.items() if ar == 0]
	funs = [(sym, ar) for sym, ar in signature.items() if ar > 0]
	var_terms = [Var(v) for v in variables]

	# depth 0: variables and constants
	yield from var_terms
	for c in consts:
		yield Fun(c, tuple())

	# higher depths
	def gen(depth: int) -> Iterable[Term]:
		if depth == 0:
			for v in var_terms:
				yield v
			for c in consts:
				yield Fun(c, tuple())
			return
		for sym, ar in funs:
			# distribute remaining depth among arguments
			for arg_depths in distribute_depth(depth - 1, ar):
				arg_lists: List[List[Term]] = [list(gen(d)) for d in arg_depths]
				for combo in cartesian_product(arg_lists):
					yield Fun(sym, tuple(combo))
	for d in range(1, max_depth + 1):
		yield from gen(d)


def distribute_depth(depth: int, arity: int) -> Iterable[Tuple[int, ...]]:
	if arity == 0:
		yield tuple()
		return
	if arity == 1:
		yield (depth,)
		return
	def rec(remaining: int, slots: int, prefix: Tuple[int, ...]):
		if slots == 0:
			if remaining == 0:
				yield prefix
			return
		for d in range(remaining + 1):
			yield from rec(remaining - d, slots - 1, prefix + (d,))
	yield from rec(depth, arity, tuple())


def cartesian_product(lists: List[List[Term]]) -> Iterable[List[Term]]:
	if not lists:
		yield []
		return
	first, rest = lists[0], lists[1:]
	for item in first:
		for tail in cartesian_product(rest):
			yield [item] + tail


def generate_conjectures(signature: Dict[str, int], variables: List[str], max_depth: int, limit: int = 1000) -> Iterable[Tuple[Term, Term]]:
	"""Generate candidate equations t1 = t2 of bounded depth, avoiding trivial syntactic equalities."""
	seen: Set[Tuple[str, str]] = set()
	terms = list(enumerate_terms(signature, variables, max_depth))
	count = 0
	for i in range(len(terms)):
		for j in range(i + 1, len(terms)):
			left, right = terms[i], terms[j]
			lrepr, rrepr = left.pretty(), right.pretty()
			key = (min(lrepr, rrepr), max(lrepr, rrepr))
			if key in seen:
				continue
			seen.add(key)
			yield (left, right)
			count += 1
			if count >= limit:
				return


def try_prove(equations: List[Tuple[Term, Term]], conjecture: Tuple[Term, Term], max_steps: int) -> bool:
	# build a rewrite system from the current knowledge only (not including the conjecture)
	rules = completion(equations, max_steps=max_steps)
	left_nf = normalize(conjecture[0], rules)
	right_nf = normalize(conjecture[1], rules)
	return left_nf == right_nf


@dataclass
class Result:
	proven: List[Tuple[Term, Term]]
	disproven: List[Tuple[Term, Term, int]]  # with domain size of countermodel
	unknown: List[Tuple[Term, Term]]


def learn(
	signature: Dict[str, int],
	axioms: List[Tuple[Term, Term]],
	max_depth: int = 3,
	max_steps: int = 100,
	domain_max: int = 3,
	variables: Optional[List[str]] = None,
	limit: int = 100,
) -> Result:
	if variables is None:
		variables = ["X", "Y", "Z"]
	proven: List[Tuple[Term, Term]] = []
	disproven: List[Tuple[Term, Term, int]] = []
	unknown: List[Tuple[Term, Term]] = []
	knowledge: List[Tuple[Term, Term]] = list(axioms)

	for conjecture in generate_conjectures(signature, variables, max_depth, limit):
		# skip if theorem is already an axiom syntactically or symmetric
		l, r = conjecture
		if any((l == a and r == b) or (l == b and r == a) for a, b in knowledge):
			continue
		try:
			if try_prove(knowledge, conjecture, max_steps=max_steps):
				proven.append(conjecture)
				knowledge.append(conjecture)
				continue
			# try to disprove by finite countermodel
			cm = find_countermodel(signature, knowledge, conjecture, domain_min=2, domain_max=domain_max)
			if cm is not None:
				(n, _interp, _env) = cm
				disproven.append((conjecture[0], conjecture[1], n))
				continue
		except Exception:
			# Any error, mark unknown and continue
			pass
		unknown.append(conjecture)

	return Result(proven=proven, disproven=disproven, unknown=unknown)