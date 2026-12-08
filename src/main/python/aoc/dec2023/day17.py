from aoc.common.day_solver import DaySolver

class Day17Solver(DaySolver):
    year = 2023
    day = 17

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        rows = len(lines)
        cols = len(lines[0])
        grid = [[int(ch) for ch in line] for line in lines]

        ans_p1 = self._shortest_heat_loss(grid, rows, cols, min_step=1, max_step=3)
        ans_p2 = self._shortest_heat_loss(grid, rows, cols, min_step=4, max_step=10)
        return ans_p1, ans_p2

    @staticmethod
    def _shortest_heat_loss(grid, rows, cols, min_step, max_step):
        target_r = rows - 1
        target_c = cols - 1
        total_states = rows * cols * 2
        INF = 10**9
        dist = [INF] * total_states

        # Max single jump cost is 9 * max_step (at most 90), so a 128-slot ring buffer suffices
        ring_mask = 127
        buckets = [[] for _ in range(128)]

        # Start at (0, 0) ready to move either horizontally (ori=0) or vertically (ori=1)
        dist[0] = 0
        dist[1] = 0
        buckets[0].append(0)
        buckets[0].append(1)

        cur_cost = 0
        remaining = 2

        while remaining > 0:
            bucket = buckets[cur_cost & ring_mask]
            if not bucket:
                cur_cost += 1
                continue

            state = bucket.pop()
            remaining -= 1

            if cur_cost > dist[state]:
                continue

            ori = state & 1
            pos = state >> 1
            r = pos // cols
            c = pos % cols

            if r == target_r and c == target_c:
                return cur_cost

            next_ori = 1 - ori
            if ori == 0:
                # Arrived horizontally -> turn North (-1, 0) or South (+1, 0)
                for dr in (-1, 1):
                    acc_cost = cur_cost
                    nr = r
                    for step in range(1, max_step + 1):
                        nr += dr
                        if not (0 <= nr < rows):
                            break
                        acc_cost += grid[nr][c]
                        if step >= min_step:
                            nstate = (nr * cols + c) * 2 + next_ori
                            if acc_cost < dist[nstate]:
                                dist[nstate] = acc_cost
                                buckets[acc_cost & ring_mask].append(nstate)
                                remaining += 1
            else:
                # Arrived vertically -> turn West (0, -1) or East (0, +1)
                row_grid = grid[r]
                row_offset = r * cols
                for dc in (-1, 1):
                    acc_cost = cur_cost
                    nc = c
                    for step in range(1, max_step + 1):
                        nc += dc
                        if not (0 <= nc < cols):
                            break
                        acc_cost += row_grid[nc]
                        if step >= min_step:
                            nstate = (row_offset + nc) * 2 + next_ori
                            if acc_cost < dist[nstate]:
                                dist[nstate] = acc_cost
                                buckets[acc_cost & ring_mask].append(nstate)
                                remaining += 1

        raise Exception("No path found")
