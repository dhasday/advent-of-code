from aoc.common.day_solver import DaySolver


class Day07Solver(DaySolver):
    year = 2024
    day = 7

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        total_p1 = 0
        total_p2 = 0

        for line in lines:
            target_str, values_str = line.split(': ')
            target = int(target_str)
            nums = [int(v) for v in values_str.split(' ')]
            # Precompute next power of 10 for each number to undo concatenation with integer modulo
            pows = [10 ** len(v) for v in values_str.split(' ')]

            if self._can_reach(target, len(nums) - 1, nums, pows, allow_concat=False):
                total_p1 += target
                total_p2 += target
            elif self._can_reach(target, len(nums) - 1, nums, pows, allow_concat=True):
                total_p2 += target

        return total_p1, total_p2

    def _can_reach(self, rem, idx, nums, pows, allow_concat):
        if idx == 0:
            return rem == nums[0]

        n = nums[idx]

        # 1. Undo multiplication: rem must be divisible by n
        if rem % n == 0 and self._can_reach(rem // n, idx - 1, nums, pows, allow_concat):
            return True

        # 2. Undo concatenation: trailing digits of rem must match n
        if allow_concat:
            p = pows[idx]
            if rem > n and rem % p == n and self._can_reach(rem // p, idx - 1, nums, pows, True):
                return True

        # 3. Undo addition: rem must stay >= nums[0]
        if rem > n and self._can_reach(rem - n, idx - 1, nums, pows, allow_concat):
            return True

        return False
