from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional
from .term import Term, Var, Fun, is_variable_name, term_signature


@dataclass(frozen=True)
class Equation:
	left: Term
	right: Term

	def pretty(self) -> str:
		return f"{self.left.pretty()} = {self.right.pretty()}"


def tokenize(s: str) -> List[str]:
	"""Very small tokenizer: identifiers, parentheses, commas, equals."""
	tokens: List[str] = []
	i = 0
	while i < len(s):
		c = s[i]
		if c.isspace():
			i += 1
			continue
		if c in '(),=':
			tokens.append(c)
			i += 1
			continue
		if c == '#':
			# comment to end of line
			break
		# identifier
		j = i
		while j < len(s) and (s[j].isalnum() or s[j] == '_'):
			j += 1
		if j == i:
			raise ValueError(f"Unexpected character: {c}")
		tokens.append(s[i:j])
		i = j
	return tokens


class Parser:
	def __init__(self, tokens: List[str]):
		self.tokens = tokens
		self.pos = 0

	def peek(self) -> Optional[str]:
		return self.tokens[self.pos] if self.pos < len(self.tokens) else None

	def consume(self, expected: Optional[str] = None) -> str:
		t = self.peek()
		if t is None:
			raise ValueError("Unexpected end of input")
		if expected is not None and t != expected:
			raise ValueError(f"Expected '{expected}', got '{t}'")
		self.pos += 1
		return t

	def parse_term(self) -> Term:
		ident = self.consume()
		if is_variable_name(ident):
			return Var(ident)
		# constant or function
		if self.peek() == '(':
			self.consume('(')
			args: List[Term] = []
			if self.peek() != ')':
				while True:
					args.append(self.parse_term())
					if self.peek() == ',':
						self.consume(',')
						continue
					break
			self.consume(')')
			return Fun(ident, tuple(args))
		return Fun(ident, tuple())

	def parse_equation(self) -> Equation:
		left = self.parse_term()
		self.consume('=')
		right = self.parse_term()
		return Equation(left, right)


def parse_equations(text: str) -> List[Equation]:
	equations: List[Equation] = []
	for raw_line in text.splitlines():
		line = raw_line.strip()
		if not line or line.startswith('#'):
			continue
		tokens = tokenize(line)
		parser = Parser(tokens)
		eq = parser.parse_equation()
		equations.append(eq)
	return equations


def signature_from_equations(equations: List[Equation]) -> Dict[str, int]:
	sig: Dict[str, int] = {}
	for eq in equations:
		for term in (eq.left, eq.right):
			ts = term_signature(term)
			for sym, ar in ts.items():
				if sym in sig and sig[sym] != ar:
					raise ValueError(f"Inconsistent arity for symbol {sym}")
				sig[sym] = ar
	return sig