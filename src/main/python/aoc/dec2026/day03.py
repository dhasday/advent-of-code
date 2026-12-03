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
        for (x0, y0), (x1, y1) in combinations(sorted(trees), 2):
            dx = x1 - x0
            dy = y1 - y0

            if dx <= 0 or dy < 0:
                continue

            t2 = x1 - dy, y1 + dx
            t3 = x0 - dy, y0 + dx
            if t2 in trees and t3 in trees:
                if dy == 0:
                    ans_one += 1
                ans_two += 1

        return ans_one, ans_two
