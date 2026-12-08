from aoc.common.day_solver import DaySolver


class Day18Solver(DaySolver):
    year = 2021
    day = 18

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        parsed = [self._parse_flat(line) for line in lines]

        # Part 1: Sum all numbers sequentially
        cur_vals, cur_depths = parsed[0]
        for next_vals, next_depths in parsed[1:]:
            cur_vals, cur_depths = self._add_and_reduce(
                cur_vals, cur_depths, next_vals, next_depths
            )
        p1 = self._magnitude(cur_vals, cur_depths)

        # Part 2: Maximum magnitude over all ordered pairs (i != j)
        best = 0
        n = len(parsed)
        for i in range(n):
            v1, d1 = parsed[i]
            for j in range(n):
                if i == j:
                    continue
                v2, d2 = parsed[j]
                rv, rd = self._add_and_reduce(v1, d1, v2, d2)
                mag = self._magnitude(rv, rd)
                if mag > best:
                    best = mag

        return p1, best

    @staticmethod
    def _parse_flat(line):
        vals = []
        depths = []
        depth = 0
        for ch in line:
            if ch == '[':
                depth += 1
            elif ch == ']':
                depth -= 1
            elif ch != ',':
                vals.append(ord(ch) - 48)
                depths.append(depth)
        return vals, depths

    @staticmethod
    def _add_and_reduce(v1, d1, v2, d2):
        vals = v1 + v2
        depths = [d + 1 for d in d1] + [d + 1 for d in d2]

        while True:
            # 1. Explode all depth-5 pairs in a single left-to-right pass
            i = 0
            n = len(vals)
            while i < n:
                if depths[i] == 5:
                    if i > 0:
                        vals[i - 1] += vals[i]
                    if i + 2 < n:
                        vals[i + 2] += vals[i + 1]
                    vals[i] = 0
                    depths[i] = 4
                    del vals[i + 1]
                    del depths[i + 1]
                    n -= 1
                i += 1

            # 2. Find the leftmost value >= 10 and split it
            did_split = False
            for i, v in enumerate(vals):
                if v >= 10:
                    left = v >> 1
                    right = v - left
                    nd = depths[i] + 1
                    vals[i] = left
                    depths[i] = nd
                    vals.insert(i + 1, right)
                    depths.insert(i + 1, nd)
                    did_split = True
                    break

            if not did_split:
                break

        return vals, depths

    @staticmethod
    def _magnitude(vals, depths):
        v_stack = []
        d_stack = []
        for v, d in zip(vals, depths):
            while d_stack and d_stack[-1] == d:
                v = 3 * v_stack.pop() + 2 * v
                d_stack.pop()
                d -= 1
            v_stack.append(v)
            d_stack.append(d)
        return v_stack[0]
