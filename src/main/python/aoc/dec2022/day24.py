from aoc.common.day_solver import DaySolver


class Day24Solver(DaySolver):
    year = 2022
    day = 24

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        height = len(lines) - 2
        width = len(lines[0]) - 2
        full_mask = (1 << width) - 1
        high_bit = 1 << (width - 1)

        start_col = lines[0].index('.') - 1
        end_col = lines[-1].index('.') - 1
        start_bit = 1 << start_col
        end_bit = 1 << end_col

        # Row bitmasks for each blizzard direction (bit c corresponds to inner column c)
        left = [0] * height
        right = [0] * height
        up = [0] * height
        down = [0] * height

        for r, line in enumerate(lines[1:-1]):
            l_mask = r_mask = u_mask = d_mask = 0
            for c, ch in enumerate(line[1:-1]):
                bit = 1 << c
                if ch == '<':
                    l_mask |= bit
                elif ch == '>':
                    r_mask |= bit
                elif ch == '^':
                    u_mask |= bit
                elif ch == 'v':
                    d_mask |= bit
            left[r] = l_mask
            right[r] = r_mask
            up[r] = u_mask
            down[r] = d_mask

        def run_trip(from_top):
            nonlocal left, right, up, down
            reach = [0] * height
            minute = 0

            while True:
                minute += 1
                # Advance all blizzards by 1 minute in O(height) bitwise operations
                left = [((m >> 1) | (high_bit if (m & 1) else 0)) for m in left]
                right = [(((m << 1) & full_mask) | (1 if (m & high_bit) else 0)) for m in right]
                up = up[1:] + up[:1]
                down = down[-1:] + down[:-1]

                # Spread reachable positions in all 4 directions + stay in place
                next_reach = [0] * height
                for r in range(height):
                    curr = reach[r]
                    spread = curr | ((curr << 1) & full_mask) | (curr >> 1)
                    if r > 0:
                        spread |= reach[r - 1]
                    if r + 1 < height:
                        spread |= reach[r + 1]

                    blocked = left[r] | right[r] | up[r] | down[r]
                    next_reach[r] = spread & ~blocked

                # Inject entry from start/end wall (waiting outside the valley is always safe)
                if from_top:
                    if not (left[0] | right[0] | up[0] | down[0]) & start_bit:
                        next_reach[0] |= start_bit
                    if next_reach[height - 1] & end_bit:
                        # Advance blizzards for the final step onto the exit tile
                        left = [((m >> 1) | (high_bit if (m & 1) else 0)) for m in left]
                        right = [(((m << 1) & full_mask) | (1 if (m & high_bit) else 0)) for m in right]
                        up = up[1:] + up[:1]
                        down = down[-1:] + down[:-1]
                        return minute + 1
                else:
                    if not (left[height - 1] | right[height - 1] | up[height - 1] | down[height - 1]) & end_bit:
                        next_reach[height - 1] |= end_bit
                    if next_reach[0] & start_bit:
                        # Advance blizzards for the final step onto the exit tile
                        left = [((m >> 1) | (high_bit if (m & 1) else 0)) for m in left]
                        right = [(((m << 1) & full_mask) | (1 if (m & high_bit) else 0)) for m in right]
                        up = up[1:] + up[:1]
                        down = down[-1:] + down[:-1]
                        return minute + 1

                reach = next_reach

        t1 = run_trip(from_top=True)
        t2 = run_trip(from_top=False)
        t3 = run_trip(from_top=True)

        return t1, t1 + t2 + t3
