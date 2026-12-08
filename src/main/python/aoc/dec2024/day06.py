from aoc.common.day_solver import DaySolver

# Directions: 0 = Up (^), 1 = Right (>), 2 = Down (v), 3 = Left (<)
DX = (0, 1, 0, -1)
DY = (-1, 0, 1, 0)
DIR_MAP = {'^': 0, '>': 1, 'v': 2, '<': 3}


class Day06Solver(DaySolver):
    year = 2024
    day = 6

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        size_y = len(lines)
        size_x = len(lines[0])

        grid = [list(line) for line in lines]
        start_x = start_y = start_d = 0

        for y, row in enumerate(grid):
            for x, val in enumerate(row):
                if val in DIR_MAP:
                    start_x, start_y, start_d = x, y, DIR_MAP[val]
                    grid[y][x] = '.'

        # Precompute jump[d][y][x] -> (stop_x, stop_y) right before the next '#', or None if off-grid
        jump = [[[None] * size_x for _ in range(size_y)] for _ in range(4)]

        # Direction 0: Up
        for x in range(size_x):
            last = None
            for y in range(size_y):
                if grid[y][x] == '#':
                    last = (x, y + 1)
                else:
                    jump[0][y][x] = last

        # Direction 2: Down
        for x in range(size_x):
            last = None
            for y in range(size_y - 1, -1, -1):
                if grid[y][x] == '#':
                    last = (x, y - 1)
                else:
                    jump[2][y][x] = last

        # Direction 3: Left
        for y in range(size_y):
            last = None
            for x in range(size_x):
                if grid[y][x] == '#':
                    last = (x + 1, y)
                else:
                    jump[3][y][x] = last

        # Direction 1: Right
        for y in range(size_y):
            last = None
            for x in range(size_x - 1, -1, -1):
                if grid[y][x] == '#':
                    last = (x - 1, y)
                else:
                    jump[1][y][x] = last

        # Part 1: Walk original path to collect visited cells
        cx, cy, cd = start_x, start_y, start_d
        visited_no_change = {(cx, cy)}

        while True:
            nx = cx + DX[cd]
            ny = cy + DY[cd]
            if not (0 <= nx < size_x and 0 <= ny < size_y):
                break
            if grid[ny][nx] == '#':
                cd = (cd + 1) & 3
            else:
                visited_no_change.add((nx, ny))
                cx, cy = nx, ny

        # Part 2: Test placing a new obstacle on each visited cell (except start)
        total_variations = 0
        stride = size_x * 4
        candidates = visited_no_change - {(start_x, start_y)}

        for ox, oy in candidates:
            cx, cy, cd = start_x, start_y, start_d
            seen_turns = set()

            while True:
                target = jump[cd][cy][cx]
                hit_new = False

                if cd == 0 and cx == ox and oy < cy:
                    if target is None or oy >= target[1]:
                        nx, ny = ox, oy + 1
                        hit_new = True
                elif cd == 2 and cx == ox and oy > cy:
                    if target is None or oy <= target[1]:
                        nx, ny = ox, oy - 1
                        hit_new = True
                elif cd == 3 and cy == oy and ox < cx:
                    if target is None or ox >= target[0]:
                        nx, ny = ox + 1, oy
                        hit_new = True
                elif cd == 1 and cy == oy and ox > cx:
                    if target is None or ox <= target[0]:
                        nx, ny = ox - 1, oy
                        hit_new = True

                if not hit_new:
                    if target is None:
                        break
                    nx, ny = target

                cd = (cd + 1) & 3
                state_id = ny * stride + nx * 4 + cd
                if state_id in seen_turns:
                    total_variations += 1
                    break
                seen_turns.add(state_id)
                cx, cy = nx, ny

        return len(visited_no_change), total_variations
