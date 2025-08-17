from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Iterable, Set, Union


@dataclass(frozen=True)
class Term:
	"""Abstract base for terms."""
	def is_variable(self) -> bool:
		return False

	def variables(self) -> Set[str]:
		raise NotImplementedError

	def size(self) -> int:
		raise NotImplementedError

	def substitute(self, substitution: Dict[str, Term]) -> Term:
		raise NotImplementedError

	def pretty(self) -> str:
		raise NotImplementedError


@dataclass(frozen=True)
class Var(Term):
	name: str

	def is_variable(self) -> bool:
		return True

	def variables(self) -> Set[str]:
		return {self.name}

	def size(self) -> int:
		return 1

	def substitute(self, substitution: Dict[str, Term]) -> Term:
		return substitution.get(self.name, self)

	def pretty(self) -> str:
		return self.name


@dataclass(frozen=True)
class Fun(Term):
	symbol: str
	args: Tuple[Term, ...]

	def variables(self) -> Set[str]:
		vars_set: Set[str] = set()
		for arg in self.args:
			vars_set |= arg.variables()
		return vars_set

	def size(self) -> int:
		return 1 + sum(arg.size() for arg in self.args)

	def substitute(self, substitution: Dict[str, Term]) -> Term:
		return Fun(self.symbol, tuple(arg.substitute(substitution) for arg in self.args))

	def pretty(self) -> str:
		if not self.args:
			return self.symbol
		return f"{self.symbol}(" + ", ".join(arg.pretty() for arg in self.args) + ")"


def is_variable_name(name: str) -> bool:
	return len(name) > 0 and name[0].isupper()


def occurs_check(var: str, term: Term, substitution: Dict[str, Term]) -> bool:
	"""Check whether var occurs in term under current substitution."""
	term_evaluated = apply_substitution(term, substitution)
	return var in term_evaluated.variables()


def apply_substitution(term: Term, substitution: Dict[str, Term]) -> Term:
	return term.substitute(substitution)


def unify(term_left: Term, term_right: Term) -> Optional[Dict[str, Term]]:
	"""Robinson unification algorithm. Returns a most general unifier or None."""
	worklist: List[Tuple[Term, Term]] = [(term_left, term_right)]
	subst: Dict[str, Term] = {}

	while worklist:
		s, t = worklist.pop()
		s = apply_substitution(s, subst)
		t = apply_substitution(t, subst)
		if s == t:
			continue
		if isinstance(s, Var):
			if occurs_check(s.name, t, subst):
				return None
			subst[s.name] = t
			continue
		if isinstance(t, Var):
			if occurs_check(t.name, s, subst):
				return None
			subst[t.name] = s
			continue
		if isinstance(s, Fun) and isinstance(t, Fun):
			if s.symbol != t.symbol or len(s.args) != len(t.args):
				return None
			for sa, ta in zip(s.args, t.args):
				worklist.append((sa, ta))
			continue
		return None

	return subst


def all_subterms(term: Term) -> Iterable[Tuple[Tuple[int, ...], Term]]:
	"""Yield pairs (position, subterm). Position is a tuple of argument indices."""
	yield ((), term)
	if isinstance(term, Fun):
		for idx, arg in enumerate(term.args):
			for pos, sub in all_subterms(arg):
				yield ((idx,) + pos, sub)


def replace_subterm(term: Term, position: Tuple[int, ...], replacement: Term) -> Term:
	if not position:
		return replacement
	if not isinstance(term, Fun):
		raise ValueError("Invalid position for replacement in non-function term")
	idx = position[0]
	new_args = list(term.args)
	new_args[idx] = replace_subterm(new_args[idx], position[1:], replacement)
	return Fun(term.symbol, tuple(new_args))


def term_signature(term: Term) -> Dict[str, int]:
	sig: Dict[str, int] = {}
	def visit(t: Term) -> None:
		if isinstance(t, Fun):
			arity = len(t.args)
			if t.symbol in sig and sig[t.symbol] != arity:
				raise ValueError(f"Inconsistent arity for symbol {t.symbol}")
			sig[t.symbol] = arity
			for a in t.args:
				visit(a)
	visit(term)
	return sig