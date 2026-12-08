from fractions import Fraction

import numpy as np
from z3 import Solver, sat, Reals

from aoc.common.day_solver import DaySolver


class Day07Solver(DaySolver):
    year = 2026
    day = 7

    eqs = None
    var_to_eqs = None

    def add_eq(self, coeffs, bx, by):
        clean = {k: float(v) for k, v in coeffs.items() if v != 0}
        if not clean:
            return
        eq_id = len(self.eqs)
        self.eqs.append([clean, float(bx), float(by)])
        for v in clean:
            self.var_to_eqs.setdefault(v, set()).add(eq_id)

    def _load_equations(self):
        lines = self.load_all_input_lines()

        self.eqs = []
        self.var_to_eqs = {}

        for line in lines:
            match line.split():
                case [target, "is", "at", coords]:
                    x, y = map(int, coords.split(','))
                    self.add_eq({target: 1}, x, y)

                case [target, "is", offset, "from", ref]:
                    dx, dy = map(int, offset.split(','))
                    coeffs = {target: 1}
                    coeffs[ref] = coeffs.get(ref, 0) - 1
                    self.add_eq(coeffs, dx, dy)

                case [target, "is", "between", ref1, "and", ref2]:
                    coeffs = {}
                    coeffs[ref1] = coeffs.get(ref1, 0) + 1
                    coeffs[ref2] = coeffs.get(ref2, 0) + 1
                    coeffs[target] = coeffs.get(target, 0) - 2
                    self.add_eq(coeffs, 0, 0)

                case _:
                    raise Exception('input parsing error')

    def _solve_equations(self):
        # Sparse Gaussian elimination using minimum-degree variable ordering
        pivots = []
        for var, eids in list(self.var_to_eqs.items()):
            if not eids:
                continue

            piv_id = min(eids, key=lambda eid: len(self.eqs[eid][0]))
            piv_coeffs, piv_x, piv_y = self.eqs[piv_id]
            scale = piv_coeffs[var]

            for k in piv_coeffs:
                piv_coeffs[k] /= scale
                self.var_to_eqs[k].discard(piv_id)
            piv_x /= scale
            piv_y /= scale
            self.eqs[piv_id] = [piv_coeffs, piv_x, piv_y]
            pivots.append((var, piv_id))

            for eid in list(eids):
                coeffs, bx, by = self.eqs[eid]
                factor = coeffs.pop(var)
                eids.discard(eid)

                for k, v in piv_coeffs.items():
                    if k == var:
                        continue
                    new_val = coeffs.get(k, 0.0) - factor * v
                    if abs(new_val) < 1e-9:
                        coeffs.pop(k, None)
                        self.var_to_eqs[k].discard(eid)
                    else:
                        coeffs[k] = new_val
                        self.var_to_eqs[k].add(eid)

                self.eqs[eid][1] = bx - factor * piv_x
                self.eqs[eid][2] = by - factor * piv_y

        # Back-substitution (any unpivoted free variables safely default to 0.0)
        solved = {}
        for var, piv_id in reversed(pivots):
            coeffs, bx, by = self.eqs[piv_id]
            for k, v in coeffs.items():
                if k != var:
                    sx, sy = solved.get(k, (0.0, 0.0))
                    bx -= v * sx
                    by -= v * sy
            solved[var] = (bx, by)

        return solved

    def solve_puzzles(self):
        def get_pos(label):
            x, y = solved[label]
            return f"{round(x)},{round(y)}"

        self._load_equations()
        solved = self._solve_equations()
        return get_pos('SHOVEL'), get_pos('X')

Day07Solver().print_results()
