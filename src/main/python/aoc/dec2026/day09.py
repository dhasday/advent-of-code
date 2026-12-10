from aoc.common.day_solver import DaySolver
from aoc.common.helpers import apply_deltas, STANDARD_DIRECTIONS

OPPOSITE = {
    (0, -1): (0, 1),
    (0, 1): (0, -1),
    (-1, 0): (1, 0),
    (1, 0): (-1, 0),
}

TRACE_DIRECTIONS = {
    "#": set(),
    ".": set(STANDARD_DIRECTIONS),
    "|": {(0, -1), (0, 1)},
    "-": {(-1, 0), (1, 0)},
    "F": {(1, 0), (0, 1)},
    "7": {(-1, 0), (0, 1)},
    "L": {(1, 0), (0, -1)},
    "J": {(-1, 0), (0, -1)},
}

COSTS = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

COSTS_BY_DIR = [(TRACE_DIRECTIONS.get(sym), value) for sym, value in COSTS.items()]


class Day09Solver(DaySolver):
    year = 2026
    day = 9

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        grid = {
            (x, y): TRACE_DIRECTIONS[val].copy()
            for y, line in enumerate(lines)
            for x, val in enumerate(line)
        }

        grid = self._solve_grid(grid, reduce_unknowns=False)
        ans_one = self._get_cost(grid)

        grid = self._solve_grid(grid, reduce_unknowns=True)
        ans_two = self._get_cost(grid)

        return ans_one, ans_two

    def _solve_grid(self, grid, reduce_unknowns):
        changed = True
        while changed:
            changed = False
            for pos, directions in grid.items():
                if len(directions) <= 2:
                    continue

                # Keep directions where the neighbor still allows the opposite incoming direction
                valid_dirs = set()
                locked_dirs = set()
                for direction in directions:
                    inbound_connections = grid.get(apply_deltas(pos, direction), [])
                    if OPPOSITE[direction] in inbound_connections:
                        valid_dirs.add(direction)
                        # Directions pointing to neighbors that are already locked in (degree 2)
                        if len(inbound_connections) == 2:
                            locked_dirs.add(direction)

                if len(locked_dirs) == 2:
                    valid_dirs = locked_dirs
                elif reduce_unknowns and len(locked_dirs) == 1 and len(valid_dirs) > 2:
                    # Walk along the single connected chain to its other open end
                    only_dir = next(iter(locked_dirs))
                    curr = apply_deltas(pos, only_dir)
                    prev = pos
                    while len(grid[curr]) == 2:
                        came_from = (prev[0] - curr[0], prev[1] - curr[1])
                        next_dir = next(iter(grid[curr] - {came_from}))
                        prev, curr = curr, apply_deltas(curr, next_dir)

                    # Forbid connecting directly back to the other end of this same chain
                    closing_dir = (curr[0] - pos[0], curr[1] - pos[1])
                    valid_dirs.discard(closing_dir)

                if valid_dirs != directions:
                    grid[pos] = valid_dirs
                    changed = True
        return grid

    def _get_cost(self, grid):
        total = 0
        for pos, dirs in grid.items():
            for syms, cost in COSTS_BY_DIR:
                if syms == dirs:
                    total += cost * (1 + 1000 * pos[0] + pos[1])
                    break
        return total
