from aoc.common.day_solver import DaySolver


class Day25Solver(DaySolver):
    year = 2021
    day = 25

    def solve_puzzle_one(self):
        lines = self.load_all_input_lines()
        height = len(lines)
        width = len(lines[0])
        high_bit = 1 << (width - 1)

        # Bit c represents column c (bit 0 = leftmost column, bit width-1 = rightmost column)
        east = [0] * height
        south = [0] * height

        for r, line in enumerate(lines):
            e_mask = 0
            s_mask = 0
            for c, ch in enumerate(line):
                if ch == '>':
                    e_mask |= 1 << c
                elif ch == 'v':
                    s_mask |= 1 << c
            east[r] = e_mask
            south[r] = s_mask

        step = 0
        while True:
            step += 1
            moved = False

            # 1. Move all east-facing cucumbers ('>') simultaneously per row
            for r in range(height):
                e = east[r]
                if not e:
                    continue
                occ = e | south[r]
                # Shift east by +1 column (bit c -> bit c+1, wrapping high_bit -> bit 0)
                shifted = ((e & ~high_bit) << 1) | (1 if (e & high_bit) else 0)
                can_enter = shifted & ~occ
                if can_enter:
                    moved = True
                    # Origin bits of cucumbers that successfully moved east
                    vacated = (can_enter >> 1) | (high_bit if (can_enter & 1) else 0)
                    east[r] = (e ^ vacated) | can_enter

            # 2. Move all south-facing cucumbers ('v') simultaneously across rows
            next_south = south[:]
            for r in range(height):
                s = south[r]
                if not s:
                    continue
                nr = 0 if r + 1 == height else r + 1
                occ_below = east[nr] | south[nr]
                can_drop = s & ~occ_below
                if can_drop:
                    moved = True
                    next_south[r] ^= can_drop
                    next_south[nr] |= can_drop
            south = next_south

            if not moved:
                return step

    def solve_puzzle_two(self):
        return 'ALL DONE!'
