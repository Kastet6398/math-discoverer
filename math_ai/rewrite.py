from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Iterable
from .term import Term, Var, Fun, all_subterms, replace_subterm, unify


@dataclass(frozen=True)
class Rule:
	left: Term
	right: Term

	def pretty(self) -> str:
		return f"{self.left.pretty()} -> {self.right.pretty()}"


def try_match(pattern: Term, subject: Term, env: Optional[Dict[str, Term]] = None) -> Optional[Dict[str, Term]]:
	"""Pattern match (pattern variables are Vars)."""
	if env is None:
		env = {}
	if isinstance(pattern, Var):
		bound = env.get(pattern.name)
		if bound is None:
			env[pattern.name] = subject
			return env
		return env if bound == subject else None
	if isinstance(pattern, Fun) and isinstance(subject, Fun):
		if pattern.symbol != subject.symbol or len(pattern.args) != len(subject.args):
			return None
		env_local = dict(env)
		for pa, sa in zip(pattern.args, subject.args):
			env_local = try_match(pa, sa, env_local)
			if env_local is None:
				return None
		return env_local
	return None


def rewrite_once(term: Term, rules: List[Rule]) -> Optional[Term]:
	for position, sub in all_subterms(term):
		for rule in rules:
			match_env = try_match(rule.left, sub)
			if match_env is not None:
				replacement = rule.right.substitute(match_env)
				return replace_subterm(term, position, replacement)
	return None


def normalize(term: Term, rules: List[Rule], max_steps: int = 10_000) -> Term:
	current = term
	steps = 0
	while steps < max_steps:
		next_term = rewrite_once(current, rules)
		if next_term is None:
			break
		current = next_term
		steps += 1
	return current


def orient_equation(left: Term, right: Term) -> Optional[Rule]:
	"""Heuristic orientation by size and lexicographic order."""
	ls = left.size()
	rs = right.size()
	if ls == rs:
		# break ties by string form
		if left.pretty() == right.pretty():
			return None
		if left.pretty() > right.pretty():
			return Rule(left, right)
		return Rule(right, left)
	if ls > rs:
		return Rule(left, right)
	return Rule(right, left)


def critical_pairs(rule_a: Rule, rule_b: Rule) -> Iterable[Tuple[Term, Term]]:
	"""Compute critical pairs between two rules."""
	l1, r1 = rule_a.left, rule_a.right
	l2, r2 = rule_b.left, rule_b.right
	for position, sub in all_subterms(l1):
		if isinstance(sub, Var):
			continue
		mgu = unify(sub, l2)
		if mgu is None:
			continue
		l1_inst = l1.substitute(mgu)
		r1_inst = r1.substitute(mgu)
		l2_inst = l2.substitute(mgu)
		r2_inst = r2.substitute(mgu)
		s_left = replace_subterm(l1_inst, position, r2_inst)
		s_right = r1_inst
		yield (s_left, s_right)


def reduce_rule(rule: Rule, rules: List[Rule]) -> Rule:
	new_left = normalize(rule.left, rules)
	new_right = normalize(rule.right, rules)
	return Rule(new_left, new_right)


def completion(equations: List[Tuple[Term, Term]], max_steps: int = 10_000, rule_cap: int = 200) -> List[Rule]:
	"""A lightweight Knuth–Bendix completion. Returns a rule set (may be incomplete)."""
	rules: List[Rule] = []
	pending: List[Tuple[Term, Term]] = list(equations)
	steps = 0
	while pending and steps < max_steps and len(rules) < rule_cap:
		left, right = pending.pop(0)
		# simplify sides by current rules
		left = normalize(left, rules)
		right = normalize(right, rules)
		if left == right:
			steps += 1
			continue
		orientation = orient_equation(left, right)
		if orientation is None:
			# cannot orient, keep as equation for later
			pending.append((left, right))
			steps += 1
			continue
		# reduce new rule by existing rules, and existing rules by it
		new_rule = reduce_rule(orientation, rules)
		# remove trivial rules
		if new_rule.left == new_rule.right:
			steps += 1
			continue
		# simplify existing rules with the new rule
		updated_rules: List[Rule] = []
		for r in rules:
			reduced = reduce_rule(r, [new_rule] + [rr for rr in rules if rr != r])
			if reduced.left != reduced.right:
				updated_rules.append(reduced)
		rules = updated_rules
		# add new rule
		rules.append(new_rule)
		# generate critical pairs with all rules (including itself)
		for r in rules:
			for s_left, s_right in critical_pairs(new_rule, r):
				# simplify pair and enqueue
				s_left_n = normalize(s_left, rules)
				s_right_n = normalize(s_right, rules)
				if s_left_n != s_right_n:
					pending.append((s_left_n, s_right_n))
		steps += 1
	return rules