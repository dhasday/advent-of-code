from collections import deque, defaultdict
from dataclasses import dataclass, field

from aoc.common.a_star_search import AStarSearch
from aoc.common.breadth_first_search import BreadthFirstSearch
from aoc.common.day_solver import DaySolver
from aoc.common.helpers import STANDARD_DIRECTIONS, apply_deltas


@dataclass
class Region:
    paths: set[tuple[int, int]] = field(default_factory=set)
    crystals: set[tuple[int, int]] = field(default_factory=set)
    robots: set[tuple[int, int]] = field(default_factory=set)
    shelters: set[tuple[int, int]] = field(default_factory=set)

class Day10Solver(DaySolver):
    year = 2026
    day = 10

    def setup(self):
        # lines = self.load_all_input_lines(example=True)
        lines = self.load_all_input_lines()

        region_start = 0
        cur_region = Region()
        self.regions = [cur_region]
        for y, line in enumerate(lines):
            if line == '':
                cur_region = Region()
                self.regions.append(cur_region)
                region_start = y + 1
            for x, val in enumerate(line):
                pos = x, y - region_start
                if val == '#':
                    cur_region.crystals.add(pos)
                elif val == '.':
                    cur_region.paths.add(pos)
                elif val == '@':
                    cur_region.robots.add(pos)
                    cur_region.paths.add(pos)
                elif val == 'S':
                    cur_region.shelters.add(pos)
                    cur_region.paths.add(pos)
                else:
                    raise ValueError(f'Invalid value {val}')

    def solve_puzzle_one(self):
        result = 1
        for region in self.regions:
            result *= self._min_independent_moves(region)
        return result

    def solve_puzzle_two(self):
        result = 1
        for region in self.regions:
            result *= self._min_broadcast_moves(region)
        return result

    def _min_independent_moves(self, region):
        def find_adj_nodes(node):
            adj = []
            for offset in STANDARD_DIRECTIONS:
                other = apply_deltas(node, offset)
                if other in region.paths:
                    adj.append(other)
            return adj

        bfs = BreadthFirstSearch(find_adj_nodes)

        total = 0
        for robot in region.robots:
            result = bfs.find_path_to_any(robot, region.shelters)
            total += len(result) - 1
        return total

    def _min_broadcast_moves(self, region):
        def cost_heuristic(node_1, node_2):
            max_dist = 0
            for pos in node_1:
                dist = distances[pos]
                if dist > max_dist:
                    max_dist = dist
            return max_dist

        def find_adj_nodes(node):
            adj = []
            for offset in STANDARD_DIRECTIONS:
                next_robots = set()
                for robot_pos in node:
                    next_pos = precomputed_moves[robot_pos][offset]
                    next_robots.add(next_pos if next_pos in region.paths else robot_pos)

                next_robots = tuple(sorted(next_robots))
                if next_robots != node and len(next_robots) == len(region.shelters):
                    adj.append((next_robots, 1))
            return adj

        search = AStarSearch(cost_heuristic, find_adj_nodes)

        start_pos = tuple(sorted(region.robots))
        target_pos = tuple(sorted(region.shelters))

        distances = self._get_min_distances(region)
        precomputed_moves = self._precompute_all_moves(region)
        result = search.find_shortest_path(start_pos, target_pos)

        return len(result) - 1

    def _get_min_distances(self, region):
        distances = {shelter: 0 for shelter in region.shelters}
        queue = deque(region.shelters)

        while queue:
            curr = queue.popleft()
            next_dist = distances[curr] + 1

            for offset in STANDARD_DIRECTIONS:
                neighbor = apply_deltas(curr, offset)
                if neighbor in region.paths and neighbor not in distances:
                    distances[neighbor] = next_dist
                    queue.append(neighbor)

        return distances

    def _precompute_all_moves(self, region):
        computed_moves = defaultdict(dict)
        for path in region.paths:
            for offset in STANDARD_DIRECTIONS:
                computed_moves[path][offset] = apply_deltas(path, offset)
        return computed_moves




Day10Solver().print_results()
