from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple, Dict, Iterable
from itertools import product
from z3 import ForAll, BoolRef, SortRef, Consts


@dataclass
class TermBuilder:
	U: SortRef
	constants: Dict[str, object]
	functions: Dict[str, object]
	var_names: str = "x y z"

	def variables(self) -> Tuple:
		return Consts(self.var_names, self.U)

	def term_space(self, max_depth: int) -> List:
		# Build terms up to max_depth using constants, variables, and functions
		xs = list(self.variables())
		base = xs + list(self.constants.values())
		terms_by_depth: List[List] = [base]
		if max_depth <= 0:
			return base
		for depth in range(1, max_depth + 1):
			layer: List = []
			for name, f in self.functions.items():
				arity = f.arity()
				prev_terms = [t for d in terms_by_depth for t in d]
				for args in product(prev_terms, repeat=arity):
					layer.append(f(*args))
			terms_by_depth.append(layer)
		return [t for d in terms_by_depth for t in d]

	def equalities(self, max_depth: int, limit: int = 2000) -> Iterable:
		terms = self.term_space(max_depth)
		seen = set()
		count = 0
		for i, s in enumerate(terms):
			for j, t in enumerate(terms):
				if j < i:
					continue
				key = (str(s), str(t))
				if key in seen:
					continue
				seen.add(key)
				yield s == t
				count += 1
				if count >= limit:
					return


def universally_close(conj: BoolRef, U: SortRef, var_names: str = "x y z") -> BoolRef:
	xs = list(Consts(var_names, U))
	return ForAll(xs, conj)