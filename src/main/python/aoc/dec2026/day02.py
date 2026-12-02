from collections import defaultdict, Counter

from aoc.common.day_solver import DaySolver


COLOR_ORDER = 'roygbv'

class Day02Solver(DaySolver):
    year = 2026
    day = 2

    move_distances = None

    def setup(self):
        self.move_distances = defaultdict(dict)
        for idx, c1 in enumerate(COLOR_ORDER):
            cur_order = COLOR_ORDER[idx:] + COLOR_ORDER[:idx]
            for i in range(len(cur_order)):
                self.move_distances[c1][cur_order[i]] = i if i > 0 else 6

    def solve_puzzle_one(self):
        line = self.load_only_input_line()

        cur_color = 'r'
        total = 0
        for next_char in line:
            total += self.move_distances[cur_color][next_char]
            cur_color = next_char

        return total

    def solve_puzzle_two(self):
        line = self.load_only_input_line()

        counter = Counter(line)

        to_visit = set(counter.keys())

        total = 0
        cur_char = 'r'
        if cur_char in to_visit:
            total += counter[cur_char] * 6

        while len(to_visit) > 0:
            to_visit.discard(cur_char)
            next_char = None
            next_dist = 0
            for value in to_visit:
                dist = self.move_distances[cur_char][value]
                if dist > next_dist:
                    next_char = value
                    next_dist = dist

            if next_char is None:
                break

            cur_char = next_char
            total += next_dist + (6 * (counter[cur_char] - 1))
        return total