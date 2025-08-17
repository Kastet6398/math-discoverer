from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List
from z3 import SortRef, Const, Consts, Function, FuncDeclRef


@dataclass(frozen=True)
class FunctionSymbol:
    name: str
    arity: int


@dataclass
class Signature:
    sort_name: str = "U"
    constants: List[str] = None
    functions: List[FunctionSymbol] = None

    def __post_init__(self) -> None:
        if self.constants is None:
            self.constants = []
        if self.functions is None:
            self.functions = []


def build_z3_signature(sig: Signature):
    """Create a Z3 uninterpreted sort and function declarations for the signature."""
    from z3 import DeclareSort, Function, Const
    U = DeclareSort(sig.sort_name)
    consts: Dict[str, Const] = {}
    for c in sig.constants:
        consts[c] = Const(c, U)
    funs: Dict[str, FuncDeclRef] = {}
    for f in sig.functions:
        domain = [U for _ in range(f.arity)]
        funs[f.name] = Function(f.name, *(domain + [U]))
    return U, consts, funs


def make_vars(names: str, sort: SortRef):
    return Consts(names, sort)