from bisect import bisect_left, bisect_right
from itertools import combinations, pairwise
from aoc.common import helpers
from aoc.common.day_solver import DaySolver


class Day09Solver(DaySolver):
    year = 2025
    day = 9

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        points = [tuple(helpers.parse_all_numbers(line)) for line in lines]

        h_edges = []
        v_edges = []
        for (x1, y1), (x2, y2) in pairwise(points):
            if y1 == y2:
                h_edges.append((y1, x1, x2) if x1 < x2 else (y1, x2, x1))
            elif x1 == x2:
                v_edges.append((x1, y1, y2) if y1 < y2 else (x1, y2, y1))
            else:
                raise Exception(f"Invalid coordinate pair! {(x1, y1)} and {(x2, y2)}")

        # Sort edges by sweep coordinate so bisect slices only the active range
        h_edges.sort()
        v_edges.sort()
        h_ys = [e[0] for e in h_edges]
        v_xs = [e[0] for e in v_edges]

        # Store lightweight (area, i, j) tuples instead of 5-tuples
        candidates = [
            ((abs(x1 - x2) + 1) * (abs(y1 - y2) + 1), i, j)
            for (i, (x1, y1)), (j, (x2, y2)) in combinations(enumerate(points), 2)
        ]
        candidates.sort(reverse=True)

        max_area = candidates[0][0]
        max_in_region = 0

        for area, i, j in candidates:
            x1, y1 = points[i]
            x2, y2 = points[j]
            x_min, x_max = (x1, x2) if x1 < x2 else (x2, x1)
            y_min, y_max = (y1, y2) if y1 < y2 else (y2, y1)

            # Only check horizontal edges with y_min < y < y_max
            h_start = bisect_right(h_ys, y_min)
            h_end = bisect_left(h_ys, y_max)
            if any(low <= x_min < high or low < x_max <= high for _, low, high in h_edges[h_start:h_end]):
                continue

            # Only check vertical edges with x_min < x < x_max
            v_start = bisect_right(v_xs, x_min)
            v_end = bisect_left(v_xs, x_max)
            if any(low <= y_min < high or low < y_max <= high for _, low, high in v_edges[v_start:v_end]):
                continue

            max_in_region = area
            break

        return max_area, max_in_region
