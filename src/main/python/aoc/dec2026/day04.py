from aoc.common.day_solver import DaySolver


class Day04Solver(DaySolver):
    year = 2026
    day = 4

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        ans_one = sum(self._find_shortest_instruction(line) for line in lines)
        ans_two = self._find_shortest_instruction(''.join(lines))
        return ans_one, ans_two

    def _find_shortest_instruction(self, line):
        unique_colors = set(line) - {'?'}
        num_colors = len(unique_colors)
        if num_colors <= 1:
            return 1

        n = len(line)
        for size in range(num_colors, n):
            # Check each residue class (offset 0..size-1) using C-level string slicing
            for offset in range(size):
                col = set(line[offset::size])
                col.discard('?')
                if len(col) > 1:
                    break
            else:
                return size

        return n
