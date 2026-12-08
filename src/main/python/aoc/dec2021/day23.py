import heapq
from aoc.common.day_solver import DaySolver

HALL_STOPS = (0, 1, 3, 5, 7, 9, 10)
ROOM_ENTRANCE = (2, 4, 6, 8)
STEP_COST = (1, 10, 100, 1000)
CHAR_TO_TYPE = {'A': 0, 'B': 1, 'C': 2, 'D': 3}

PATH_STOPS = [[() for _ in range(4)] for _ in range(7)]
PATH_DIST = [[0] * 4 for _ in range(7)]

for h_idx, hx in enumerate(HALL_STOPS):
    for r_idx, rx in enumerate(ROOM_ENTRANCE):
        PATH_DIST[h_idx][r_idx] = abs(hx - rx)
        lo, hi = (hx + 1, rx) if hx < rx else (rx, hx - 1)
        PATH_STOPS[h_idx][r_idx] = tuple(
            i for i, sx in enumerate(HALL_STOPS) if lo <= sx <= hi
        )

# Hallway stop indices strictly between room r1 and room r2
ROOM_TO_ROOM_STOPS = [[() for _ in range(4)] for _ in range(4)]
for r1 in range(4):
    for r2 in range(4):
        if r1 != r2:
            lo, hi = (r1 + 2, r2 + 1) if r1 < r2 else (r2 + 2, r1 + 1)
            ROOM_TO_ROOM_STOPS[r1][r2] = tuple(range(lo, hi + 1))

class Day23Solver(DaySolver):
    year = 2021
    day = 23

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        rooms_p1 = tuple(
            (CHAR_TO_TYPE[lines[2][col]], CHAR_TO_TYPE[lines[3][col]])
            for col in (3, 5, 7, 9)
        )

        extra_top = (3, 2, 1, 0)
        extra_bot = (3, 1, 0, 2)
        rooms_p2 = tuple(
            (rooms_p1[r][0], extra_top[r], extra_bot[r], rooms_p1[r][1])
            for r in range(4)
        )

        p1 = self._min_energy(rooms_p1, depth=2)
        p2 = self._min_energy(rooms_p2, depth=4)
        return p1, p2

    @staticmethod
    def _min_energy(init_rooms, depth):
        empty_hall = (-1, -1, -1, -1, -1, -1, -1)
        goal_rooms = tuple((r,) * depth for r in range(4))
        goal_state = (empty_hall, goal_rooms)
        start_state = (empty_hall, init_rooms)

        def heuristic(hall, rooms):
            h_cost = 0
            for h_idx, amph in enumerate(hall):
                if amph != -1:
                    h_cost += (PATH_DIST[h_idx][amph] + 1) * STEP_COST[amph]

            for r_idx, room in enumerate(rooms):
                rx = ROOM_ENTRANCE[r_idx]
                bad_depth = -1
                for d in range(depth - 1, -1, -1):
                    if room[d] != r_idx:
                        bad_depth = d
                        break
                # Add triangular entry cost (1 + 2 + ... + bad_depth + 1) for amphipods entering this room
                entry_steps = (bad_depth + 1) * (bad_depth + 2) // 2
                h_cost += entry_steps * STEP_COST[r_idx]

                for d in range(bad_depth + 1):
                    amph = room[d]
                    if amph != -1:
                        steps_out = d + 1
                        horiz = abs(rx - ROOM_ENTRANCE[amph]) if amph != r_idx else 2
                        h_cost += (steps_out + horiz) * STEP_COST[amph]
            return h_cost

        pq = [(heuristic(empty_hall, init_rooms), 0, start_state)]
        best_cost = {start_state: 0}

        while pq:
            f_score, g_cost, state = heapq.heappop(pq)
            if state == goal_state:
                return g_cost
            if g_cost > best_cost.get(state, 10**9):
                continue

            hall, rooms = state

            # 1a. Forced macro-move: Hallway -> Home Room
            forced_home = False
            for h_idx, amph in enumerate(hall):
                if amph == -1:
                    continue
                room = rooms[amph]
                if any(slot != -1 and slot != amph for slot in room):
                    continue
                if any(hall[mid] != -1 for mid in PATH_STOPS[h_idx][amph]):
                    continue

                target_d = depth - 1
                while room[target_d] != -1:
                    target_d -= 1

                move_cost = (PATH_DIST[h_idx][amph] + target_d + 1) * STEP_COST[amph]
                new_hall = hall[:h_idx] + (-1,) + hall[h_idx + 1:]
                new_room = room[:target_d] + (amph,) + room[target_d + 1:]
                new_rooms = rooms[:amph] + (new_room,) + rooms[amph + 1:]
                nxt_state = (new_hall, new_rooms)
                ng = g_cost + move_cost

                if ng < best_cost.get(nxt_state, 10**9):
                    best_cost[nxt_state] = ng
                    heapq.heappush(pq, (ng + heuristic(new_hall, new_rooms), ng, nxt_state))
                forced_home = True
                break

            if forced_home:
                continue

            # 1b. Forced macro-move: Incomplete Room -> Home Room directly
            for r_idx, room in enumerate(rooms):
                src_d = -1
                amph = -1
                for d in range(depth):
                    if room[d] != -1:
                        src_d = d
                        amph = room[d]
                        break
                if amph == -1 or amph == r_idx:
                    continue

                dest_room = rooms[amph]
                if any(slot != -1 and slot != amph for slot in dest_room):
                    continue
                if any(hall[mid] != -1 for mid in ROOM_TO_ROOM_STOPS[r_idx][amph]):
                    continue

                target_d = depth - 1
                while dest_room[target_d] != -1:
                    target_d -= 1

                horiz = abs(ROOM_ENTRANCE[r_idx] - ROOM_ENTRANCE[amph])
                move_cost = (src_d + 1 + horiz + target_d + 1) * STEP_COST[amph]

                new_src = room[:src_d] + (-1,) + room[src_d + 1:]
                new_dst = dest_room[:target_d] + (amph,) + dest_room[target_d + 1:]
                new_rooms = list(rooms)
                new_rooms[r_idx] = new_src
                new_rooms[amph] = new_dst
                nxt_state = (hall, tuple(new_rooms))
                ng = g_cost + move_cost

                if ng < best_cost.get(nxt_state, 10**9):
                    best_cost[nxt_state] = ng
                    heapq.heappush(pq, (ng + heuristic(hall, nxt_state[1]), ng, nxt_state))
                forced_home = True
                break

            if forced_home:
                continue

            # 2. Room -> Hallway stops
            for r_idx, room in enumerate(rooms):
                if all(slot == -1 or slot == r_idx for slot in room):
                    continue

                src_d = 0
                while room[src_d] == -1:
                    src_d += 1
                amph = room[src_d]

                new_room = room[:src_d] + (-1,) + room[src_d + 1:]
                new_rooms = rooms[:r_idx] + (new_room,) + rooms[r_idx + 1:]
                step_unit = STEP_COST[amph]
                steps_out = src_d + 1

                for h_idx in range(r_idx + 1, -1, -1):
                    if hall[h_idx] != -1:
                        break
                    move_cost = (steps_out + PATH_DIST[h_idx][r_idx]) * step_unit
                    new_hall = hall[:h_idx] + (amph,) + hall[h_idx + 1:]
                    nxt_state = (new_hall, new_rooms)
                    ng = g_cost + move_cost
                    if ng < best_cost.get(nxt_state, 10**9):
                        best_cost[nxt_state] = ng
                        heapq.heappush(pq, (ng + heuristic(new_hall, new_rooms), ng, nxt_state))

                for h_idx in range(r_idx + 2, 7):
                    if hall[h_idx] != -1:
                        break
                    move_cost = (steps_out + PATH_DIST[h_idx][r_idx]) * step_unit
                    new_hall = hall[:h_idx] + (amph,) + hall[h_idx + 1:]
                    nxt_state = (new_hall, new_rooms)
                    ng = g_cost + move_cost
                    if ng < best_cost.get(nxt_state, 10**9):
                        best_cost[nxt_state] = ng
                        heapq.heappush(pq, (ng + heuristic(new_hall, new_rooms), ng, nxt_state))

        raise Exception("No solution found")
