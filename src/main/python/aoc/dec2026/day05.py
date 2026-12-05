import re

from aoc.common.day_solver import DaySolver


class Day05Solver(DaySolver):
    year = 2026
    day = 5

    def solve_puzzles(self):
        line = self.load_only_input_line()

        buttons = [self._get_action(button) for button in re.findall(r'\[(.*?)\]', line)]

        ans_one = 0

        depth = 0
        seen = {0}
        to_visit = {0}
        while to_visit:
            if depth == 3:
                ans_one = sum(seen)

            next_to_visit = set()
            for cur_value in to_visit:
                for func in buttons:
                    next_value = func(cur_value)
                    if next_value not in seen and next_value < 10_000:
                        seen.add(next_value)
                        next_to_visit.add(next_value)

            to_visit = next_to_visit
            depth += 1

        ans_two = sum(seen)
        if depth <= 3:
            ans_one = ans_two

        return ans_one, ans_two

    def _get_action(self, button):
        if button == 'oct':
            return lambda cur: int(f"{cur:o}")
        elif button == 'bksp':
            return lambda cur: cur // 10
        elif '*' in button:
            num = int(button[1:])
            return lambda cur: cur * num
        elif '/' in button:
            num = int(button[1:])
            return lambda cur: cur // num
        elif '->' in button:
            nums = [v for v in button.split('->')]
            return lambda cur: int(str(cur).replace(nums[0], nums[1]))
        else:
            return lambda cur: int(str(cur) + button)
