from __future__ import annotations
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict, Optional
import orjson
from z3 import BoolRef

from axiomath.z3_backend import prove_or_disprove, ProofResult


@dataclass
class Attempt:
	idx: int
	status: str
	elapsed_s: float
	formula_str: str
	details: str
	model: Optional[Dict] = None


class Learner:
	def __init__(self, axioms: List[BoolRef], out_path: Path):
		self.axioms = list(axioms)
		self.out_path = out_path
		self.out_path.parent.mkdir(parents=True, exist_ok=True)

	def try_conjectures(self, formulas: List[BoolRef], timeout_ms: int) -> List[Attempt]:
		attempts: List[Attempt] = []
		for idx, fml in enumerate(formulas):
			start = time.time()
			res: ProofResult = prove_or_disprove(self.axioms, fml, timeout_ms=timeout_ms)
			elapsed = time.time() - start
			attempt = Attempt(
				idx=idx,
				status=res.status,
				elapsed_s=elapsed,
				formula_str=str(fml),
				details=res.details,
				model=res.model,
			)
			attempts.append(attempt)
			# online learning: add proven theorems to axioms
			if res.status == "proved":
				self.axioms.append(fml)
			self._append_jsonl(attempt)
		return attempts

	def _append_jsonl(self, attempt: Attempt) -> None:
		with self.out_path.open("ab") as f:
			f.write(orjson.dumps(asdict(attempt)) + b"\n")