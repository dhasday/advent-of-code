from aoc.common.day_solver import DaySolver

class Day15Solver(DaySolver):
    year = 2021
    day = 15

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        base_h = len(lines)
        base_w = len(lines[0])
        base_grid = [[int(ch) for ch in line] for line in lines]

        p1 = self._shortest_risk(base_grid, base_w, base_h, tiles=1)
        p2 = self._shortest_risk(base_grid, base_w, base_h, tiles=5)
        return p1, p2

    @staticmethod
    def _shortest_risk(base_grid, base_w, base_h, tiles):
        width = base_w * tiles
        height = base_h * tiles
        stride = width + 2
        INF = 10**9

        # Flat 1D grid padded with a 1-cell INF border so no bounds checks are needed
        risk = [INF] * ((height + 2) * stride)
        for ty in range(tiles):
            for tx in range(tiles):
                shift = ty + tx
                for y in range(base_h):
                    src_row = base_grid[y]
                    dst_offset = (ty * base_h + y + 1) * stride + tx * base_w + 1
                    for x in range(base_w):
                        val = src_row[x] + shift
                        if val > 9:
                            val -= 9
                        risk[dst_offset + x] = val

        start = stride + 1
        target = height * stride + width

        dist = [INF] * len(risk)
        dist[start] = 0

        # Edge weights are 1..9, so a 16-slot circular bucket queue handles all active costs
        buckets = [[] for _ in range(16)]
        buckets[0].append(start)

        cur_cost = 0
        remaining = 1

        while remaining > 0:
            bucket = buckets[cur_cost & 15]
            if not bucket:
                cur_cost += 1
                continue

            pos = bucket.pop()
            remaining -= 1

            if cur_cost > dist[pos]:
                continue
            if pos == target:
                return cur_cost

            for npos in (pos - 1, pos + 1, pos - stride, pos + stride):
                ncost = cur_cost + risk[npos]
                if ncost < dist[npos]:
                    dist[npos] = ncost
                    buckets[ncost & 15].append(npos)
                    remaining += 1

        raise Exception("No path found")
