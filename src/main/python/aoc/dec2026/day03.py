from bisect import bisect_right
from itertools import combinations

from aoc.common.day_solver import DaySolver


class Day03Solver(DaySolver):
    year = 2026
    day = 3

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        height = len(lines)

        # Group x-coordinates by row y (naturally sorted)
        rows = [
            [x for x, val in enumerate(line) if val == '#']
            for line in lines
        ]
        row_sets = [set(r) for r in rows]

        ans_one = 0
        ans_two = 0

        for y0, r0 in enumerate(rows):
            max_dx_same_row = height - 1 - y0
            for i, x0 in enumerate(r0):
                # 1. Same row (dy == 0): slice from i + 1 so dx is always > 0
                for x1 in r0[i + 1:]:
                    dx = x1 - x0
                    if dx > max_dx_same_row:
                        break

                    target_row = row_sets[y0 + dx]
                    if x0 in target_row and x1 in target_row:
                        ans_one += 1
                        ans_two += 1

                # 2. Lower rows (dy > 0): bisect_right jumps directly to x1 > x0
                max_y1 = min(height - 1, y0 + x0)
                for y1 in range(y0 + 1, max_y1 + 1):
                    dy = y1 - y0
                    max_dx = height - 1 - y1
                    r1 = rows[y1]
                    start_idx = bisect_right(r1, x0)

                    for x1 in r1[start_idx:]:
                        dx = x1 - x0
                        if dx > max_dx:
                            break

                        if (x1 - dy) in row_sets[y1 + dx] and (x0 - dy) in row_sets[y0 + dx]:
                            ans_two += 1

        return ans_one, ans_two


Day03Solver().print_results()