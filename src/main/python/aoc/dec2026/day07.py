from z3 import Solver, sat, Reals

from aoc.common.day_solver import DaySolver


class Day07Solver(DaySolver):
    year = 2026
    day = 7

    def solve_puzzles(self):
        def _get_point(label):
            if label not in points:
                points[label] = Reals(f"{label}_x {label}_y")
            return points[label]

        def _get_pos(label):
            point_x, point_y = points[label]
            return f"{model[point_x]},{model[point_y]}"

        lines = self.load_all_input_lines()

        solver = Solver()
        points = {}
        for line in lines:
            match line.split():
                case [target, "is", "at", coords]:
                    target_x, target_y = _get_point(target)
                    x, y = map(int, coords.split(','))
                    solver.add(target_x == x, target_y == y)

                case [target, "is", offset, "from", ref]:
                    target_x, target_y = _get_point(target)
                    ref_x, ref_y = _get_point(ref)
                    dx, dy = map(int, offset.split(','))
                    solver.add(
                        ref_x + dx == target_x,
                        ref_y + dy == target_y
                    )

                case [target, "is", "between", ref1, "and", ref2]:
                    target_x, target_y = _get_point(target)
                    ref1_x, ref1_y = _get_point(ref1)
                    ref2_x, ref2_y = _get_point(ref2)
                    solver.add(
                        ref1_x + ref2_x == 2 * target_x,
                        ref1_y + ref2_y == 2 * target_y
                    )

                case _:
                    raise Exception('input parsing error')

        if solver.check() != sat:
            raise Exception('Failed to solve')
        model = solver.model()

        return _get_pos('SHOVEL'), _get_pos('X')


Day07Solver().print_results()
