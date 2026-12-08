import math

from aoc.common import helpers
from aoc.common.day_solver import DaySolver


class Day14Solver(DaySolver):
    year = 2024
    day = 14

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        size_x = 101
        size_y = 103
        mid_x = size_x // 2
        mid_y = size_y // 2

        xs, ys, vxs, vys = [], [], [], []
        for line in lines:
            px, py, vx, vy = helpers.parse_all_numbers(line)
            xs.append(px)
            ys.append(py)
            vxs.append(vx)
            vys.append(vy)

        # Part 1: Direct calculation at t = 100
        q0 = q1 = q2 = q3 = 0
        for px, py, vx, vy in zip(xs, ys, vxs, vys):
            nx = (px + vx * 100) % size_x
            ny = (py + vy * 100) % size_y
            if nx < mid_x:
                if ny < mid_y:
                    q0 += 1
                elif ny > mid_y:
                    q1 += 1
            elif nx > mid_x:
                if ny < mid_y:
                    q2 += 1
                elif ny > mid_y:
                    q3 += 1
        ans_one = q0 * q1 * q2 * q3

        # Part 2: Find the X-clustering offset (mod 101) and Y-clustering offset (mod 103) separately
        def best_offset(coords, vels, mod):
            best_t = 0
            best_var = math.inf
            for t in range(mod):
                cur = [(p + v * t) % mod for p, v in zip(coords, vels)]
                mean = sum(cur) / len(cur)
                var = sum((x - mean) ** 2 for x in cur)
                if var < best_var:
                    best_var = var
                    best_t = t
            return best_t

        tx = best_offset(xs, vxs, size_x)
        ty = best_offset(ys, vys, size_y)

        # Combine t ≡ tx (mod 101) and t ≡ ty (mod 103) via Chinese Remainder Theorem
        inv_x = pow(size_x, -1, size_y)
        ans_two = tx + size_x * (((ty - tx) * inv_x) % size_y)

        return ans_one, ans_two
