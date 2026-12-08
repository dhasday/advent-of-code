import re

from aoc.common.day_solver import DaySolver

REGEX_HAS_REPEAT = re.compile(r"^(\d+)(\1)+$")


class Day02Solver(DaySolver):
    year = 2025
    day = 2

    def solve_puzzles(self):
        line = self.load_only_input_line()

        ranges = []
        for part in line.split(','):
            low_s, high_s = part.split('-')
            ranges.append((int(low_s), int(high_s)))

        answer_one = 0
        answer_two = 0

        for low, high in ranges:
            min_len = len(str(low))
            max_len = len(str(high))

            seen_two = set()
            seen_one = set()

            for length in range(min_len, max_len + 1):
                for k in range(1, length // 2 + 1):
                    if length % k != 0:
                        continue

                    # Multiplier that repeats a k-digit number (length // k) times
                    mult = (10**length - 1) // (10**k - 1)

                    # Base must be an exact k-digit integer within [low, high] after scaling
                    b_start = max(10 ** (k - 1), (low + mult - 1) // mult)
                    b_end = min(10**k - 1, high // mult)

                    if b_start <= b_end:
                        is_part_one = (length == 2 * k)
                        for base in range(b_start, b_end + 1):
                            val = base * mult
                            seen_two.add(val)
                            if is_part_one:
                                seen_one.add(val)

            answer_one += sum(seen_one)
            answer_two += sum(seen_two)

        return answer_one, answer_two
