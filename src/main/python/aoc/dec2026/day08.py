import math

from aoc.common.day_solver import DaySolver


class Day08Solver(DaySolver):
    year = 2026
    day = 8

    PART2_OFFSET = 100_000_000_000_000

    def solve_puzzles(self):
        def _get_answer(start):
            return ''.join(
                self._get_char(seed, idx) for idx in range(start - 1, start + length - 1)
            )

        lines = self.load_all_input_lines()

        seed = lines[0].split(' ')[1]
        p1_start = int(lines[1].split(' ')[2])
        p2_start = p1_start + self.PART2_OFFSET
        length = int(lines[2].split(' ')[2])

        return _get_answer(p1_start), _get_answer(p2_start)

    def _get_char(self, seed, index):
        seed_length = len(seed)
        cur_idx = index

        while cur_idx >= seed_length:
            step = self._get_block_index(cur_idx - seed_length)
            block_start = seed_length + (step - 1) * step // 2
            cur_idx = 2 * (step - 1) - (cur_idx - block_start)

        return seed[cur_idx]

    def _get_block_index(self, index):
        low = 1
        high = math.isqrt(2 * index) + 2

        while low < high:
            mid = low + (high - low) // 2
            tri = mid * (mid + 1) // 2  # Triangular sequence size

            if tri > index:
                high = mid
            else:
                low = mid + 1

        return low
