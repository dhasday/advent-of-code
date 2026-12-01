import math
from collections import Counter

from aoc.common.day_solver import DaySolver


class Day01Solver(DaySolver):
    year = 2026
    day = 1

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        counts = Counter(line for line in lines).most_common()

        ans_one = self._product(counts[:3])
        ans_two = self._product(counts[-3:])

        return ans_one, ans_two

    def _product(self, values):
        return math.prod(int(v[0]) for v in values)
