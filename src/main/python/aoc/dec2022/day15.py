from aoc.common.day_solver import DaySolver
from aoc.common.helpers import ALL_NUMBERS_REGEX


class Day15Solver(DaySolver):
    year = 2022
    day = 15

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        p1_target = 2_000_000
        bound = 4_000_000

        sensors = []
        p1_ranges = []

        # Track outer diagonal boundary lines (radius + 1):
        # u = x + y lines (positive vs negative side of diamond)
        # v = x - y lines (positive vs negative side of diamond)
        u_pos, u_neg = set(), set()
        v_pos, v_neg = set(), set()

        for line in lines:
            sx, sy, bx, by = map(int, ALL_NUMBERS_REGEX.findall(line))
            dist = abs(sx - bx) + abs(sy - by)
            sensors.append((sx, sy, dist))

            # Part 1 interval at y = 2,000,000
            dy = abs(sy - p1_target)
            if dy <= dist:
                dx = dist - dy
                p1_ranges.append((sx - dx, sx + dx))

            # Part 2 outer perimeter lines (dist + 1)
            r1 = dist + 1
            u_pos.add(sx + sy + r1)
            u_neg.add(sx + sy - r1)
            v_pos.add(sx - sy + r1)
            v_neg.add(sx - sy - r1)

        # Merge Part 1 intervals
        p1_ranges.sort()
        merged = []
        lo, hi = p1_ranges[0]
        for cur_lo, cur_hi in p1_ranges[1:]:
            if cur_lo - 1 <= hi:
                if cur_hi > hi:
                    hi = cur_hi
            else:
                merged.append((lo, hi))
                lo, hi = cur_lo, cur_hi
        merged.append((lo, hi))
        p1 = sum(h - l for l, h in merged)

        # Part 2: Intersect opposing outer boundary lines u = x + y and v = x - y
        candidate_u = u_pos & u_neg
        candidate_v = v_pos & v_neg

        p2 = None
        for u in candidate_u:
            for v in candidate_v:
                if (u + v) & 1:
                    continue
                x = (u + v) >> 1
                y = (u - v) >> 1
                if 0 <= x <= bound and 0 <= y <= bound:
                    if all(abs(x - sx) + abs(y - sy) > dist for sx, sy, dist in sensors):
                        p2 = x * 4_000_000 + y
                        break
            if p2 is not None:
                break

        return p1, p2
