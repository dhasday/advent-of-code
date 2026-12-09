from aoc.common.day_solver import DaySolver


class Day15Solver(DaySolver):
    year = 2020
    day = 15

    def solve_puzzles(self):
        line = self.load_only_input_line()
        numbers = [int(n) for n in line.split(',')]

        limit = 30_000_000
        # Spoken numbers up to turn 30,000,000 never exceed ~27,000,000
        last_said = [0] * limit

        for turn, num in enumerate(numbers[:-1], start=1):
            last_said[num] = turn

        last_val = numbers[-1]

        # Phase 1: Run up to turn 2020 without branch checks in the main loop
        for turn in range(len(numbers), 2020):
            prev = last_said[last_val]
            last_said[last_val] = turn
            last_val = turn - prev if prev else 0

        ans_one = last_val

        # Phase 2: 4x unrolled loop from turn 2020 to 30,000,000 (29,997,980 is divisible by 4)
        for turn in range(2020, limit, 4):
            prev = last_said[last_val]
            last_said[last_val] = turn
            last_val = turn - prev if prev else 0

            t1 = turn + 1
            prev = last_said[last_val]
            last_said[last_val] = t1
            last_val = t1 - prev if prev else 0

            t2 = turn + 2
            prev = last_said[last_val]
            last_said[last_val] = t2
            last_val = t2 - prev if prev else 0

            t3 = turn + 3
            prev = last_said[last_val]
            last_said[last_val] = t3
            last_val = t3 - prev if prev else 0

        return ans_one, last_val
