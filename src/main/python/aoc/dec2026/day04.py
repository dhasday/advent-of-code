from aoc.common.day_solver import DaySolver


class Day04Solver(DaySolver):
    year = 2026
    day = 4

    def setup(self):
        pass

    def solve_puzzle_one(self):
        lines = self.load_all_input_lines()

        total = 0
        for line in lines:
            total += self._find_shortest_instruction(line)

        return total

    def solve_puzzle_two(self):
        lines = self.load_all_input_lines()
        return self._find_shortest_instruction(''.join(lines))

    def _find_shortest_instruction(self, line):
        unique_colors = set()
        color_positions = list()
        for idx, color in enumerate(line):
            if color != '?':
                color_positions.append((idx, color))
                unique_colors.add(color)

        if len(unique_colors) <= 1:
            return 1

        for i in range(len(unique_colors), len(line)):
            result = self._test_length(color_positions, i)
            if result:
                return i

        return len(line)

    def _test_length(self, color_positions, size):
        potential = {}
        for loc, color in color_positions:
            idx = loc % size
            if idx not in potential:
                potential[idx] = color
            elif potential[idx] != color:
                return False
        return True
