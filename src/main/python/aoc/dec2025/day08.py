import math
from collections import defaultdict

from aoc.common import helpers
from aoc.common.day_solver import DaySolver


class Day08Solver(DaySolver):
    year = 2025
    day = 8

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        p1_target = 1000

        points = list({tuple(helpers.parse_all_numbers(line)) for line in lines})
        n = len(points)

        # Determine bounding box to size a ~10x10x10 3D spatial grid
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        zs = [p[2] for p in points]
        span = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs), 1)
        cell_size = max(1, span // 8)

        # Bucket point indices into 3D cells
        grid = defaultdict(list)
        for idx, (x, y, z) in enumerate(points):
            grid[(x // cell_size, y // cell_size, z // cell_size)].append(idx)

        # Only compute distances within the same cell or 26 adjacent cells
        edges = []
        neighbor_offsets = [
            (dx, dy, dz)
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            for dz in (-1, 0, 1)
        ]

        for (cx, cy, cz), cell_pts in grid.items():
            for dx, dy, dz in neighbor_offsets:
                ncell = (cx + dx, cy + dy, cz + dz)
                if ncell not in grid:
                    continue
                for i in cell_pts:
                    x1, y1, z1 = points[i]
                    for j in grid[ncell]:
                        if i < j:
                            x2, y2, z2 = points[j]
                            ddx = x1 - x2
                            ddy = y1 - y2
                            ddz = z1 - z2
                            edges.append((ddx * ddx + ddy * ddy + ddz * ddz, i, j))

        edges.sort()

        parent = list(range(n))
        size = [1] * n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        answer_one = 0
        answer_two = 0

        for count, (_, i, j) in enumerate(edges):
            if count == p1_target:
                root_sizes = sorted(
                    (size[k] for k in range(n) if parent[k] == k),
                    reverse=True,
                )
                answer_one = math.prod(root_sizes[:3])

            r1 = find(i)
            r2 = find(j)
            if r1 == r2:
                continue

            if size[r1] < size[r2]:
                r1, r2 = r2, r1
            parent[r2] = r1
            size[r1] += size[r2]

            if size[r1] == n:
                answer_two = points[i][0] * points[j][0]
                break

        return answer_one, answer_two
