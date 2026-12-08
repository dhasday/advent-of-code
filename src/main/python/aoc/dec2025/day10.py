from collections import deque
from math import gcd

from aoc.common import helpers
from aoc.common.day_solver import DaySolver


class Day10Solver(DaySolver):
    year = 2025
    day = 10

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        light_pushes = 0
        digit_pushes = 0
        for line in lines:
            parts = line.split(' ')
            light_str = parts[0][1:-1]
            digit_target = tuple(helpers.parse_all_numbers(parts[-1][1:-1]))
            buttons = [helpers.parse_all_numbers(part) for part in parts[1:-1]]

            light_pushes += self._get_min_pushes_lights(light_str, buttons)
            digit_pushes += self._get_min_pushes_joltage(digit_target, buttons)

        return light_pushes, digit_pushes

    @staticmethod
    def _get_min_pushes_lights(light_str, buttons):
        target = 0
        for idx, ch in enumerate(light_str):
            if ch == '#':
                target |= 1 << idx

        if target == 0:
            return 0

        btn_masks = []
        for button in buttons:
            mask = 0
            for idx in button:
                mask |= 1 << idx
            btn_masks.append(mask)

        visited = {0}
        queue = deque([(0, 0)])
        while queue:
            state, dist = queue.popleft()
            next_dist = dist + 1
            for mask in btn_masks:
                nxt = state ^ mask
                if nxt == target:
                    return next_dist
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, next_dist))

        raise Exception("No light solution found")

    @staticmethod
    def _get_min_pushes_joltage(target, buttons):
        num_digits = len(target)
        num_btns = len(buttons)

        # Max possible presses for each button is bounded by the smallest target digit it touches
        upper_bounds = [
            min((target[d] for d in btn), default=0)
            for btn in buttons
        ]

        # Build integer augmented matrix [A | b]
        mat = [[0] * (num_btns + 1) for _ in range(num_digits)]
        for col, btn in enumerate(buttons):
            for d in btn:
                mat[d][col] = 1
        for row, val in enumerate(target):
            mat[row][num_btns] = val

        # Fraction-free Gauss-Jordan elimination to RREF
        pivots = []
        pivot_row = 0
        for col in range(num_btns):
            sel = next((r for r in range(pivot_row, num_digits) if mat[r][col] != 0), None)
            if sel is None:
                continue

            mat[pivot_row], mat[sel] = mat[sel], mat[pivot_row]
            piv_val = mat[pivot_row][col]
            if piv_val < 0:
                mat[pivot_row] = [-v for v in mat[pivot_row]]
                piv_val = -piv_val

            for r in range(num_digits):
                if r != pivot_row and mat[r][col] != 0:
                    factor = mat[r][col]
                    row_r = mat[r]
                    row_p = mat[pivot_row]
                    g = 0
                    for c in range(num_btns + 1):
                        val = row_r[c] * piv_val - factor * row_p[c]
                        row_r[c] = val
                        if val != 0:
                            g = gcd(g, abs(val))
                    if g > 1:
                        for c in range(num_btns + 1):
                            row_r[c] //= g

            pivots.append((pivot_row, col))
            pivot_row += 1
            if pivot_row == num_digits:
                break

        pivot_cols = {col for _, col in pivots}
        free_cols = [c for c in range(num_btns) if c not in pivot_cols]

        # Fast path: uniquely determined system (0 free variables)
        if not free_cols:
            total = 0
            for r, c in pivots:
                total += mat[r][num_btns] // mat[r][c]
            return total

        # Extract pivot row equations: piv_val * x_piv = rhs - sum(coeff * x_free)
        eqs = []
        for r, c in pivots:
            piv_val = mat[r][c]
            rhs = mat[r][num_btns]
            terms = [(idx, mat[r][fc]) for idx, fc in enumerate(free_cols) if mat[r][fc] != 0]
            eqs.append((piv_val, rhs, terms))

        # Group equations by the depth at which all their free variables have been assigned
        eqs_at_depth = [[] for _ in range(len(free_cols) + 1)]
        for piv_val, rhs, terms in eqs:
            max_f = max((f_idx for f_idx, _ in terms), default=-1)
            eqs_at_depth[max_f + 1].append((piv_val, rhs, terms))

        # Tighten static (lo, hi) bounds for free variables using single-variable pivot constraints
        free_bounds = [[0, upper_bounds[c]] for c in free_cols]
        for piv_val, rhs, terms in eqs:
            if len(terms) == 1:
                f_idx, coeff = terms[0]
                if coeff > 0:
                    free_bounds[f_idx][1] = min(free_bounds[f_idx][1], rhs // coeff)
                elif coeff < 0:
                    free_bounds[f_idx][0] = max(free_bounds[f_idx][0], (rhs + coeff + 1) // coeff)

        best = float('inf')
        chosen = [0] * len(free_cols)

        def search(idx, partial_sum):
            nonlocal best
            for piv_val, rhs, terms in eqs_at_depth[idx]:
                num = rhs
                for f_idx, coeff in terms:
                    num -= coeff * chosen[f_idx]
                if num < 0 or num % piv_val != 0:
                    return
                partial_sum += num // piv_val
                if partial_sum >= best:
                    return

            if idx == len(free_cols):
                best = partial_sum
                return

            lo, hi = free_bounds[idx]
            for val in range(lo, hi + 1):
                if partial_sum + val >= best:
                    break
                chosen[idx] = val
                search(idx + 1, partial_sum + val)

        search(0, 0)
        return int(best)
