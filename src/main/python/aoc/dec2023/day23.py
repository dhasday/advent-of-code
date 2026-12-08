from aoc.common.day_solver import DaySolver

SLOPE_DIR = {
    '<': (0, -1),
    '^': (-1, 0),
    '>': (0, 1),
    'v': (1, 0),
}
DIRS = ((0, -1), (-1, 0), (0, 1), (1, 0))


class Day23Solver(DaySolver):
    year = 2023
    day = 23

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        height = len(lines)
        width = len(lines[0])

        start = (0, lines[0].index('.'))
        target = (height - 1, lines[-1].index('.'))

        # 1. Identify all junction coordinates and map each to an integer ID 0..N-1
        junction_list = [start, target]
        for r in range(1, height - 1):
            row = lines[r]
            for c in range(1, width - 1):
                if row[c] != '#':
                    neighbors = (
                        (lines[r - 1][c] != '#')
                        + (lines[r + 1][c] != '#')
                        + (row[c - 1] != '#')
                        + (row[c + 1] != '#')
                    )
                    if neighbors > 2:
                        junction_list.append((r, c))

        n = len(junction_list)
        j_to_id = {pos: idx for idx, pos in enumerate(junction_list)}

        adj_p1 = [[] for _ in range(n)]
        adj_p2 = [[] for _ in range(n)]

        # 2. Walk each non-branching corridor from every junction in one pass
        for u, (sr, sc) in enumerate(junction_list):
            for dr, dc in DIRS:
                nr, nc = sr + dr, sc + dc
                if not (0 <= nr < height and 0 <= nc < width) or lines[nr][nc] == '#':
                    continue

                can_forward = True
                can_reverse = True
                prev_r, prev_c = sr, sc
                curr_r, curr_c = nr, nc
                dist = 1

                while (curr_r, curr_c) not in j_to_id:
                    ch = lines[curr_r][curr_c]
                    if ch in SLOPE_DIR:
                        sdr, sdc = SLOPE_DIR[ch]
                        if (curr_r - prev_r, curr_c - prev_c) != (sdr, sdc):
                            can_forward = False
                        else:
                            can_reverse = False

                    for adr, adc in DIRS:
                        nxt_r, nxt_c = curr_r + adr, curr_c + adc
                        if (nxt_r != prev_r or nxt_c != prev_c) and lines[nxt_r][nxt_c] != '#':
                            prev_r, prev_c = curr_r, curr_c
                            curr_r, curr_c = nxt_r, nxt_c
                            dist += 1
                            break

                v = j_to_id[(curr_r, curr_c)]
                if u < v:
                    adj_p2[u].append((v, dist))
                    adj_p2[v].append((u, dist))
                    if can_forward:
                        adj_p1[u].append((v, dist))
                    if can_reverse:
                        adj_p1[v].append((u, dist))

        # Target ID is 1; force penultimate junction to go straight to target in Part 2
        target_id = 1
        penultimate_id, final_dist = adj_p2[target_id][0]
        adj_p2[penultimate_id] = [(target_id, final_dist)]

        # Prune backward outer-perimeter edges in Part 2:
        # Outer-ring junctions have degree 3; moving backward (smaller r + c) along the ring walls off target
        is_perimeter = [len(adj_p2[u]) == 3 for u in range(n)]
        is_perimeter[0] = False
        is_perimeter[target_id] = False
        is_perimeter[penultimate_id] = False

        for u in range(2, n):
            if is_perimeter[u]:
                ru, cu = junction_list[u]
                adj_p2[u] = [
                    (v, w) for v, w in adj_p2[u]
                    if not (is_perimeter[v] and (junction_list[v][0] + junction_list[v][1] < ru + cu))
                ]

        ans_p1 = self._longest_path(adj_p1, 0, target_id)
        ans_p2 = self._longest_path(adj_p2, 0, target_id)
        return ans_p1, ans_p2

    @staticmethod
    def _longest_path(adj, start_id, target_id):
        n = len(adj)
        fast_adj = [
            sorted([(w, 1 << v, v) for v, w in edges], reverse=True)
            for edges in adj
        ]

        max_in = [0] * n
        for u, edges in enumerate(adj):
            for v, w in edges:
                if w > max_in[v]:
                    max_in[v] = w
        max_in[start_id] = 0

        initial_rem = sum(max_in)
        best = 0

        def dfs(u, visited_mask, dist, rem_bound):
            nonlocal best
            if u == target_id:
                if dist > best:
                    best = dist
                return

            if dist + rem_bound <= best:
                return

            for w, bit, v in fast_adj[u]:
                if not (visited_mask & bit):
                    dfs(v, visited_mask | bit, dist + w, rem_bound - max_in[v])

        dfs(start_id, 1 << start_id, 0, initial_rem)
        return best
