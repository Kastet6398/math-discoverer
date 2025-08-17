from __future__ import annotations
from typing import List, Tuple
from z3 import ForAll, And
from axiomath.signature import Signature, FunctionSymbol, build_z3_signature, make_vars


def group_like_signature() -> Tuple:
	# Uninterpreted sort U, constant e, unary inv, binary op
	sig = Signature(
		constants=["e"],
		functions=[
			FunctionSymbol("inv", 1),
			FunctionSymbol("op", 2),
		],
	)
	U, consts, funs = build_z3_signature(sig)
	return U, consts, funs


def group_like_axioms(U, consts, funs) -> List:
	x, y, z = make_vars("x y z", U)
	e = consts["e"]
	inv = funs["inv"]
	op = funs["op"]

	axioms = []
	# Associativity: (x*y)*z = x*(y*z)
	axioms.append(ForAll([x, y, z], op(op(x, y), z) == op(x, op(y, z))))
	# Identity: e*x = x and x*e = x
	axioms.append(ForAll([x], op(e, x) == x))
	axioms.append(ForAll([x], op(x, e) == x))
	# Inverse: inv(x)*x = e and x*inv(x) = e
	axioms.append(ForAll([x], op(inv(x), x) == e))
	axioms.append(ForAll([x], op(x, inv(x)) == e))
	return axioms