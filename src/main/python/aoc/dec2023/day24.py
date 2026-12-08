from fractions import Fraction
from itertools import combinations

from aoc.common import helpers
from aoc.common.day_solver import DaySolver


class Day24Solver(DaySolver):
    year = 2023
    day = 24

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        hailstones = []
        lines_2d = []
        for line in lines:
            px, py, pz, vx, vy, vz = map(int, helpers.ALL_NUMBERS_REGEX.findall(line))
            hailstones.append((px, py, pz, vx, vy, vz))
            # Precompute 2D line coefficients a*x + b*y = c (scaled by 1 since direction is invariant)
            lines_2d.append((px, py, vx, vy, vy, -vx, vy * px - vx * py))

        # Part 1: 2D Ray intersections in [2e14, 4e14]
        min_val = 200_000_000_000_000
        max_val = 400_000_000_000_000
        count = 0

        for (x1, y1, vx1, vy1, a1, b1, c1), (x2, y2, vx2, vy2, a2, b2, c2) in combinations(lines_2d, 2):
            det = a1 * b2 - a2 * b1
            if det == 0:
                continue

            x = (b2 * c1 - b1 * c2) / det
            y = (a1 * c2 - a2 * c1) / det

            if min_val <= x <= max_val and min_val <= y <= max_val:
                # Check forward in time without division: (x - x1) and vx1 must have the same sign
                if (x - x1) * vx1 >= 0 and (x - x2) * vx2 >= 0:
                    count += 1

        # Part 2: Exact 6x6 linear solve using the first 3 independent hailstones
        ans_two = self._solve_rock_position(hailstones)
        return count, ans_two

    @staticmethod
    def _solve_rock_position(hailstones):
        # Cross product helper: (p - p_i) x (v - v_i) = 0
        # Subtracting hailstone 0 from hailstone i eliminates non-linear p x v:
        # (v_0 - v_i) x p + (p_i - p_0) x v = p_i x v_i - p_0 x v_0
        def make_rows(h0, h1):
            px0, py0, pz0, vx0, vy0, vz0 = h0
            px1, py1, pz1, vx1, vy1, vz1 = h1
            dvx, dvy, dvz = vx0 - vx1, vy0 - vy1, vz0 - vz1
            dpx, dpy, dpz = px1 - px0, py1 - py0, pz1 - pz0

            rhs_x = (py1 * vz1 - pz1 * vy1) - (py0 * vz0 - pz0 * vy0)
            rhs_y = (pz1 * vx1 - px1 * vz1) - (pz0 * vx0 - px0 * vz0)
            rhs_z = (px1 * vy1 - py1 * vx1) - (px0 * vy0 - py0 * vx0)

            return [
                [0, -dvz, dvy, 0, -dpz, dpy, rhs_x],
                [dvz, 0, -dvx, dpz, 0, -dpx, rhs_y],
                [-dvy, dvx, 0, -dpy, dpx, 0, rhs_z],
            ]

        # Build 6x7 augmented matrix from hailstones 0, 1, and 2 (or fallback if parallel)
        h0 = hailstones[0]
        mat = None
        for i in range(1, len(hailstones)):
            for j in range(i + 1, len(hailstones)):
                cand = make_rows(h0, hailstones[i]) + make_rows(h0, hailstones[j])
                sol = Day24Solver._gauss_solve_6x6(cand)
                if sol is not None:
                    mat = sol
                    break
            if mat is not None:
                break

        px, py, pz = mat[0], mat[1], mat[2]
        return int(px + py + pz)

    @staticmethod
    def _gauss_solve_6x6(raw_mat):
        mat = [[Fraction(v) for v in row] for row in raw_mat]
        for col in range(6):
            piv = next((r for r in range(col, 6) if mat[r][col] != 0), None)
            if piv is None:
                return None
            mat[col], mat[piv] = mat[piv], mat[col]
            piv_val = mat[col][col]
            mat[col] = [v / piv_val for v in mat[col]]

            for r in range(6):
                if r != col and mat[r][col] != 0:
                    factor = mat[r][col]
                    mat[r] = [v - factor * pv for v, pv in zip(mat[r], mat[col])]

        return [mat[i][6] for i in range(6)]
