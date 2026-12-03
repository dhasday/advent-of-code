from collections import defaultdict
from collections import defaultdict
from itertools import permutations, combinations

from aoc.common.day_solver import DaySolver


class Day03Solver(DaySolver):
    year = 2026
    day = 3

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        trees = set()
        for y, line in enumerate(lines):
            for x, val in enumerate(line):
                if val == '#':
                    trees.add((x, y))

        ans_one = 0
        ans_two = 0
        for t0, t1 in combinations(sorted(trees), 2):
            dx = t1[0] - t0[0]
            dy = t1[1] - t0[1]

            # Only look for squares to the right or down right
            if dx <= 0 or dy < 0:
                continue

            t2 = t1[0] - dy, t1[1] + dx
            t3 = t0[0] - dy, t0[1] + dx
            if t2 in trees and t3 in trees:
                if dy == 0:
                    ans_one += 1
                ans_two += 1

        return ans_one, ans_two
