from collections import deque, defaultdict
from dataclasses import dataclass
from enum import IntEnum

from aoc.common.day_solver import DaySolver
from aoc.common.dijkstra_search import DijkstraSearch


class Direction(IntEnum):
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3


@dataclass
class Room:
    name: str
    recursive: dict[tuple[int, int], str] | None = None
    mundane: dict[tuple[int, int], str] | None = None


class Day12Solver(DaySolver):
    year = 2026
    day = 12

    def solve_puzzle_one(self):
        lines = self.load_all_input_lines()

        rooms = self._load_input(lines)
        size = len(lines[-1])

        cur_distances = {
            room.name: self._compute_mundane_distances(room, size)
            for room in rooms
        }

        for i in range(8):
            cur_distances = self._compute_recursive_distances(rooms, size, cur_distances)

        target_rooms = [r for r in rooms if r.name == 'T']
        cur_distances = self._compute_recursive_distances(target_rooms, size, cur_distances, is_final=True)

        return cur_distances['T'][Direction.WEST][Direction.EAST]

    def solve_puzzle_two(self):
        return 'ALL DONE!'

    def _load_input(self, lines):
        rooms = []
        cur_room = None
        cur_map = dict()
        base_row = 0
        for y, line in enumerate(lines):
            if 'Room' in line:
                cur_room = Room(line.split('"')[1])
                rooms.append(cur_room)
            elif line == '':
                if cur_map:
                    if cur_room.recursive is None:
                        cur_room.recursive = cur_map
                    elif cur_room.mundane is None:
                        cur_room.mundane = cur_map
                cur_map = dict()
                base_row = y + 1
            else:
                for x, char in enumerate(line):
                    if char != '#':
                        cur_map[(x, y - base_row)] = char
        cur_room.mundane = cur_map

        return rooms

    def _compute_mundane_distances(self, room, size):
        def pos_to_dir(pos):
            if pos[0] == 0:
                return Direction.WEST
            if pos[0] == size - 1:
                return Direction.EAST
            if pos[1] == 0:
                return Direction.NORTH
            if pos[1] == size - 1:
                return Direction.SOUTH
            raise Exception('Something broke"')

        entrypoints = []
        for pos in room.mundane.keys():
            if pos[0] == 0 or pos[0] == size - 1 \
                    or pos[1] == 0 or pos[1] == size - 1:
                entrypoints.append(pos)

        mundane_distances = defaultdict(dict)

        for idx, pos_1 in enumerate(entrypoints):
            dir_1 = pos_to_dir(pos_1)
            for pos_2 in entrypoints[idx + 1:]:
                dir_2 = pos_to_dir(pos_2)
                distance = self._get_distance(room, pos_1, pos_2)
                if distance is not None:
                    mundane_distances[dir_1][dir_2] = distance
                    mundane_distances[dir_2][dir_1] = distance

        return mundane_distances

    def _get_distance(self, room, start, end):
        if start == end:
            return 0

        queue = deque([(start[0], start[1], 0)])
        visited = {start}

        while queue:
            x, y, dist = queue.popleft()

            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dr, y + dc
                if (nx, ny) in room.mundane and (nx, ny) not in visited:
                    if (nx, ny) == end:
                        return dist + 1
                    visited.add((nx, ny))
                    queue.append((nx, ny, dist + 1))

        return None

    def _compute_recursive_distances(self, rooms, size, cur_distances, is_final=False):
        mid = size // 2

        outer_ports = {
            Direction.NORTH: (mid, 0, Direction.NORTH),
            Direction.EAST: (size - 1, mid, Direction.EAST),
            Direction.SOUTH: (mid, size - 1, Direction.SOUTH),
            Direction.WEST: (0, mid, Direction.WEST),
        }
        sources = {Direction.WEST: outer_ports[Direction.WEST]} if is_final else outer_ports

        next_distances = defaultdict(dict)
        for room in rooms:
            def _find_adj_nodes(cur_node):
                x, y, direction = cur_node
                neighbors = []
                for next_dir, cost in cur_distances[room.recursive[x, y]].get(direction, {}).items():
                    neighbors.append(((x, y, next_dir), cost))

                if direction == Direction.NORTH and y > 0:
                    neighbors.append(((x, y - 1, Direction.SOUTH), 1))
                elif direction == Direction.SOUTH and y + 1 < size:
                    neighbors.append(((x, y + 1, Direction.NORTH), 1))
                elif direction == Direction.WEST and x > 0:
                    neighbors.append(((x - 1, y, Direction.EAST), 1))
                elif direction == Direction.EAST and x + 1 < size:
                    neighbors.append(((x + 1, y, Direction.WEST), 1))

                return neighbors

            room_distances = defaultdict(dict)

            search = DijkstraSearch(_find_adj_nodes)
            for src_dir, src_node in sources.items():
                results = search.execute_search(src_node)
                for tgt_dir, tgt_node in outer_ports.items():
                    if src_dir != tgt_dir and tgt_node in results:
                        room_distances[src_dir][tgt_dir] = results[tgt_node].distance

            next_distances[room.name] = room_distances

        return next_distances


Day12Solver().print_results()
