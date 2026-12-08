from aoc.common.day_solver import DaySolver


class Day20Solver(DaySolver):
    year = 2024
    day = 20

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        height = len(lines)
        width = len(lines[0])

        # Store distances in a flat 2D grid; walls/out-of-bounds hold a large sentinel
        INF = 10**9
        dist_grid = [[INF] * width for _ in range(height)]

        end_x = end_y = 0
        for y, line in enumerate(lines):
            for x, val in enumerate(line):
                if val == 'E':
                    end_x, end_y = x, y
                    break

        # Walk the single non-branching path backward from E to S
        track = [(end_x, end_y)]
        dist_grid[end_y][end_x] = 0
        cx, cy = end_x, end_y
        px, py = -1, -1

        while True:
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                nx, ny = cx + dx, cy + dy
                if (nx != px or ny != py) and lines[ny][nx] != '#':
                    dist_grid[ny][nx] = len(track)
                    track.append((nx, ny))
                    px, py = cx, cy
                    cx, cy = nx, ny
                    break
            else:
                break

        # Precompute all Manhattan offsets for radius 2..20 once: (dx, dy, radius)
        offsets = []
        for dy in range(-20, 21):
            rem = 20 - abs(dy)
            for dx in range(-rem, rem + 1):
                r = abs(dx) + abs(dy)
                if r >= 2:
                    offsets.append((dx, dy, r))

        ans_p1 = 0
        ans_p2 = 0
        min_save = 100

        # Tiles with dist < min_save + 2 can never save 100 steps
        for d_cur in range(min_save + 2, len(track)):
            cx, cy = track[d_cur]
            base_limit = d_cur - min_save

            for dx, dy, r in offsets:
                nx = cx + dx
                ny = cy + dy
                if 0 <= nx < width and 0 <= ny < height:
                    if dist_grid[ny][nx] <= base_limit - r:
                        ans_p2 += 1
                        if r == 2:
                            ans_p1 += 1

        return ans_p1, ans_p2
