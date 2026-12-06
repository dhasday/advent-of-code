from collections import defaultdict

from aoc.common.day_solver import DaySolver
from aoc.common.helpers import TRANSFORMATIONS_2D


class Day06Solver(DaySolver):
    year = 2026
    day = 6

    KNOWN_LIGHTS = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }
    PART2_TARGET_LIGHT = 2026

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        connections = self._parse_connections(lines)
        grid, center_node = self._build_grid(connections)
        transform, (dx, dy) = self._find_alignment(grid)

        tx, ty = transform(grid[self.PART2_TARGET_LIGHT])
        ans_two = f"{tx + dx},{ty + dy}"

        return center_node, ans_two

    def _parse_connections(self, lines):
        connections = defaultdict(set)
        for line in lines:
            cur, rest = line.split('-')
            cur = int(cur)
            for value in rest.split(','):
                other = int(value)
                connections[cur].add(other)
                connections[other].add(cur)
        return connections

    def _build_grid(self, connections):
        # Pick an arbitrary corner node and orientation
        corner = next(node for node, conns in connections.items() if len(conns) == 2)
        right_neighbor, down_neighbor = connections[corner]
        pos_to_node = {
            (0, 0): corner,
            (1, 0): right_neighbor,
            (0, 1): down_neighbor,
        }

        self._trace_border(pos_to_node, connections, start_pos=(1, 0), dx=1, dy=0)
        self._trace_border(pos_to_node, connections, start_pos=(0, 1), dx=0, dy=1)

        max_x = max(x for x, _ in pos_to_node)
        max_y = max(y for _, y in pos_to_node)
        visited = set(pos_to_node.values())

        # Fill remaining grid in based on existing border
        for x in range(1, max_x + 1):
            for y in range(1, max_y + 1):
                above = pos_to_node[(x, y - 1)]
                left = pos_to_node[(x - 1, y)]
                candidates = (connections[above] & connections[left]) - visited
                node = next(iter(candidates))
                pos_to_node[(x, y)] = node
                visited.add(node)

        cx, cy = max_x // 2, max_y // 2
        center_node = pos_to_node[(cx, cy)]
        centered_grid = {node: (x - cx, y - cy) for (x, y), node in pos_to_node.items()}

        return centered_grid, center_node

    def _trace_border(
        self,
        pos_to_node,
        connections,
        start_pos,
        dx,
        dy,
    ) -> None:
        x, y = start_pos
        cur_node = pos_to_node[start_pos]
        visited = set(pos_to_node.values())

        # Continue along the edge until reaching the next corner
        while len(connections[cur_node]) > 2:
            next_node = None
            for node in connections[cur_node]:
                if node not in visited and len(connections[node]) < 4:
                    next_node = node
                    break
            if next_node is None:
                raise ValueError(f"Failed to trace border from node {cur_node}")

            x += dx
            y += dy
            pos_to_node[(x, y)] = next_node
            visited.add(next_node)
            cur_node = next_node

    def _find_alignment(self, grid):
        for transform in TRANSFORMATIONS_2D:
            offsets = set()
            for node, (tx, ty) in self.KNOWN_LIGHTS.items():
                rx, ry = transform(grid[node])
                offsets.add((tx - rx, ty - ry))

            if len(offsets) == 1:
                return transform, offsets.pop()
        raise Exception('something broke')


Day06Solver().print_results()
