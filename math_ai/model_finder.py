from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Tuple, Iterable, Optional
from .term import Term, Var, Fun


@dataclass
class FunctionInterp:
	arity: int
	table: Dict[Tuple[int, ...], int]


def evaluate(term: Term, env: Dict[str, int], interp: Dict[str, FunctionInterp]) -> int:
	if isinstance(term, Var):
		return env[term.name]
	if isinstance(term, Fun):
		arity = len(term.args)
		if arity == 0:
			# constant symbol
			f = interp[term.symbol]
			return f.table[tuple()]
		arg_vals = tuple(evaluate(a, env, interp) for a in term.args)
		return interp[term.symbol].table[arg_vals]
	raise ValueError("Unknown term type")


def all_envs(variable_names: List[str], domain_size: int) -> Iterable[Dict[str, int]]:
	if not variable_names:
		yield {}
		return
	first, rest = variable_names[0], variable_names[1:]
	for value in range(domain_size):
		for env_rest in all_envs(rest, domain_size):
			env_rest = dict(env_rest)
			env_rest[first] = value
			yield env_rest


def all_tuples(domain_size: int, arity: int) -> Iterable[Tuple[int, ...]]:
	if arity == 0:
		yield tuple()
		return
	if arity == 1:
		for a in range(domain_size):
			yield (a,)
		return
	# general
	def rec(prefix: Tuple[int, ...]) -> Iterable[Tuple[int, ...]]:
		if len(prefix) == arity:
			yield prefix
			return
		for v in range(domain_size):
			yield from rec(prefix + (v,))
	yield from rec(())


def iterate_function_tables(domain_size: int, arity: int) -> Iterable[Dict[Tuple[int, ...], int]]:
	# Naive cartesian product over outputs for each input tuple
	inputs = list(all_tuples(domain_size, arity))
	def rec(idx: int, table: Dict[Tuple[int, ...], int]) -> Iterable[Dict[Tuple[int, ...], int]]:
		if idx == len(inputs):
			yield dict(table)
			return
		inp = inputs[idx]
		for out in range(domain_size):
			table[inp] = out
			yield from rec(idx + 1, table)
			# cleanup not necessary because we overwrite
		yield from ()
	yield from rec(0, {})


def iterate_interpretations(signature: Dict[str, int], domain_size: int) -> Iterable[Dict[str, FunctionInterp]]:
	# WARNING: combinatorial explosion. For tiny signatures and domain sizes only.
	symbols = list(signature.items())
	def rec(idx: int, current: Dict[str, FunctionInterp]) -> Iterable[Dict[str, FunctionInterp]]:
		if idx == len(symbols):
			yield dict(current)
			return
		sym, ar = symbols[idx]
		for table in iterate_function_tables(domain_size, ar):
			current[sym] = FunctionInterp(arity=ar, table=table)
			yield from rec(idx + 1, current)
		yield from ()
	yield from rec(0, {})


def holds_equation_for_all_assignments(left: Term, right: Term, domain_size: int, interp: Dict[str, FunctionInterp]) -> bool:
	variables = sorted(list(left.variables() | right.variables()))
	for env in all_envs(variables, domain_size):
		lv = evaluate(left, env, interp)
		rv = evaluate(right, env, interp)
		if lv != rv:
			return False
	return True


def theory_holds(equations: List[Tuple[Term, Term]], domain_size: int, interp: Dict[str, FunctionInterp]) -> bool:
	for left, right in equations:
		if not holds_equation_for_all_assignments(left, right, domain_size, interp):
			return False
	return True


def find_countermodel(
	signature: Dict[str, int],
	equations: List[Tuple[Term, Term]],
	conjecture: Tuple[Term, Term],
	domain_min: int = 2,
	domain_max: int = 3,
) -> Optional[Tuple[int, Dict[str, FunctionInterp], Dict[str, int]]]:
	"""Find domain size, interpretation, and a variable assignment that falsifies conjecture while satisfying equations."""
	for n in range(domain_min, domain_max + 1):
		for interp in iterate_interpretations(signature, n):
			if not theory_holds(equations, n, interp):
				continue
			left, right = conjecture
			variables = sorted(list(left.variables() | right.variables()))
			for env in all_envs(variables, n):
				lv = evaluate(left, env, interp)
				rv = evaluate(right, env, interp)
				if lv != rv:
					return (n, interp, env)
	return None