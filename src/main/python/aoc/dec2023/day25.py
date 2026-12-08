from collections import deque
from aoc.common.day_solver import DaySolver

class Day25Solver(DaySolver):
    year = 2023
    day = 25

    def solve_puzzle_one(self):
        lines = self.load_all_input_lines()

        # Map node names to compact integer IDs 0..n-1
        node_ids = {}
        adj = []

        def get_id(name):
            idx = node_ids.get(name)
            if idx is None:
                idx = len(node_ids)
                node_ids[name] = idx
                adj.append([])
            return idx

        for line in lines:
            wire, rest = line.split(': ')
            u = get_id(wire)
            for w2 in rest.split(' '):
                v = get_id(w2)
                adj[u].append(v)
                adj[v].append(u)

        n = len(adj)

        def bfs_farthest(start):
            visited = bytearray(n)
            visited[start] = 1
            queue = deque([start])
            last = start
            while queue:
                curr = queue.popleft()
                last = curr
                for nxt in adj[curr]:
                    if not visited[nxt]:
                        visited[nxt] = 1
                        queue.append(nxt)
            return last

        # Try starting nodes until cutting 3 edge-disjoint paths disconnects the graph
        for start in range(n):
            target = bfs_farthest(start)
            blocked_edges = set()
            disconnected = False

            for attempt in range(4):
                parent = [-1] * n
                parent[start] = start
                queue = deque([start])
                visited_count = 0

                while queue:
                    curr = queue.popleft()
                    visited_count += 1
                    if curr == target:
                        break
                    for nxt in adj[curr]:
                        if parent[nxt] == -1:
                            edge = (curr, nxt) if curr < nxt else (nxt, curr)
                            if edge not in blocked_edges:
                                parent[nxt] = curr
                                queue.append(nxt)

                if parent[target] == -1:
                    # Target is disconnected after removing 3 edge-disjoint paths!
                    return visited_count * (n - visited_count)

                if attempt == 3:
                    # Both start and target were on the same side of the 3-cut; try next start
                    break

                # Remove all edges along this shortest path from start to target
                curr = target
                while curr != start:
                    prev = parent[curr]
                    edge = (prev, curr) if prev < curr else (curr, prev)
                    blocked_edges.add(edge)
                    curr = prev

        raise Exception("Failed to find 3-edge cut")

    def solve_puzzle_two(self):
        return 'ALL DONE!'
