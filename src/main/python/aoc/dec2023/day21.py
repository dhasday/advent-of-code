from aoc.common.day_solver import DaySolver

class Day21Solver(DaySolver):
    year = 2023
    day = 21

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        size = len(lines)  # 131
        half = size // 2   # 65

        # Build a 5x5 tiled 1D grid with a 1-cell '#' border so no bounds checks are needed
        tiles = 5
        span = size * tiles
        stride = span + 2
        rocks = bytearray((span + 2) * (span + 2))

        # Fill border with rocks
        for i in range(stride):
            rocks[i] = 1
            rocks[(span + 1) * stride + i] = 1
        for r in range(1, span + 1):
            row_off = r * stride
            rocks[row_off] = 1
            rocks[row_off + span + 1] = 1

        start_r = start_c = 0
        for r, line in enumerate(lines):
            for c, ch in enumerate(line):
                if ch == 'S':
                    start_r, start_c = r, c
                elif ch == '#':
                    for tr in range(tiles):
                        base_r = (tr * size + r + 1) * stride
                        for tc in range(tiles):
                            rocks[base_r + tc * size + c + 1] = 1

        # Part 1: Fast BFS on the center tile alone up to 64 steps
        center_r = 2 * size + start_r + 1
        center_c = 2 * size + start_c + 1
        center_start = center_r * stride + center_c

        min_r = 2 * size + 1
        max_r = 3 * size
        min_c = 2 * size + 1
        max_c = 3 * size

        visited_p1 = bytearray(len(rocks))
        visited_p1[center_start] = 1
        frontier = [center_start]
        ans_p1 = 1  # step 0 is even

        for step in range(1, 65):
            next_frontier = []
            for pos in frontier:
                r = pos // stride
                c = pos % stride
                for nr, nc, npos in (
                    (r - 1, c, pos - stride),
                    (r + 1, c, pos + stride),
                    (r, c - 1, pos - 1),
                    (r, c + 1, pos + 1),
                ):
                    if min_r <= nr <= max_r and min_c <= nc <= max_c:
                        if not rocks[npos] and not visited_p1[npos]:
                            visited_p1[npos] = 1
                            next_frontier.append(npos)
            frontier = next_frontier
            if (step & 1) == 0:
                ans_p1 += len(frontier)

        # Part 2: Single BFS frontier up to 65 + 2 * 131 = 327 steps across the 5x5 grid
        visited = bytearray(len(rocks))
        visited[center_start] = 1
        frontier = [center_start]
        even_count = 1  # step 0
        odd_count = 0
        points = []

        for step in range(1, half + 2 * size + 1):
            next_frontier = []
            for pos in frontier:
                for npos in (pos - stride, pos + stride, pos - 1, pos + 1):
                    if not rocks[npos] and not visited[npos]:
                        visited[npos] = 1
                        next_frontier.append(npos)
            frontier = next_frontier

            if step & 1:
                odd_count += len(frontier)
                if (step - half) % size == 0:
                    points.append(odd_count)
            else:
                even_count += len(frontier)
                if (step - half) % size == 0:
                    points.append(even_count)

        # Exact integer quadratic evaluation at n = (26501365 - 65) // 131
        n = (26501365 - half) // size
        y0, y1, y2 = points
        ans_p2 = y0 + n * (y1 - y0) + (n * (n - 1) // 2) * (y2 - 2 * y1 + y0)

        return ans_p1, ans_p2
