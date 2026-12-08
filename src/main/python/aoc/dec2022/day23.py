from aoc.common.day_solver import DaySolver


class Day23Solver(DaySolver):
    year = 2022
    day = 23

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        init_h = len(lines)

        # Add generous padding so elves never reach row 0, row H-1, or bit 0
        pad = 1000
        height = init_h + 2 * pad
        rows = [0] * height
        elf_count = 0

        for r, line in enumerate(lines):
            mask = 0
            for c, ch in enumerate(line):
                if ch == '#':
                    mask |= 1 << (c + pad)
                    elf_count += 1
            rows[r + pad] = mask

        # Track active vertical band [min_r, max_r] to avoid scanning empty padding rows
        min_r = pad
        max_r = pad + init_h - 1

        p1 = 0
        round_num = 0

        while True:
            round_num += 1
            first_dir = (round_num - 1) & 3

            # Propose moves for every active row simultaneously
            prop_n = [0] * height
            prop_s = [0] * height
            prop_w = [0] * height
            prop_e = [0] * height

            for r in range(min_r, max_r + 1):
                curr = rows[r]
                if not curr:
                    continue

                above = rows[r - 1]
                below = rows[r + 1]

                # 3-wide horizontal neighborhoods for above, current, and below rows
                n_mask = above | (above << 1) | (above >> 1)
                s_mask = below | (below << 1) | (below >> 1)
                # Bit c-1 (West) aligns with bit c via << 1; bit c+1 (East) aligns via >> 1
                w_mask = (curr << 1) | (above << 1) | (below << 1)
                e_mask = (curr >> 1) | (above >> 1) | (below >> 1)

                # Elves with at least one neighbor in any of the 8 surrounding cells
                rem = curr & (n_mask | s_mask | (curr << 1) | (curr >> 1))
                if not rem:
                    continue

                # Evaluate directions in rotating priority order: 0=N, 1=S, 2=W, 3=E
                for step in range(4):
                    d = (first_dir + step) & 3
                    if d == 0:
                        chosen = rem & ~n_mask
                        prop_n[r] = chosen
                    elif d == 1:
                        chosen = rem & ~s_mask
                        prop_s[r] = chosen
                    elif d == 2:
                        chosen = rem & ~w_mask
                        prop_w[r] = chosen
                    else:
                        chosen = rem & ~e_mask
                        prop_e[r] = chosen
                    rem &= ~chosen

            # Compute valid (non-clashing) vertical arrivals per row first
            valid_n = [0] * height  # elves arriving on row r from r+1 moving North
            valid_s = [0] * height  # elves arriving on row r from r-1 moving South
            for r in range(min_r - 1, max_r + 2):
                in_from_s = prop_n[r + 1]
                in_from_n = prop_s[r - 1]
                vert_clash = in_from_s & in_from_n
                valid_n[r] = in_from_s ^ vert_clash
                valid_s[r] = in_from_n ^ vert_clash

            # Resolve horizontal collisions and apply all valid moves
            any_moved = False
            next_min_r = min_r
            next_max_r = max_r

            for r in range(min_r - 1, max_r + 2):
                curr = rows[r]

                # Valid horizontal arrivals on row r (from right moving W, and left moving E)
                in_from_e = prop_w[r] >> 1
                in_from_w = prop_e[r] << 1
                horiz_clash = in_from_e & in_from_w
                valid_w = in_from_e ^ horiz_clash
                valid_e = in_from_w ^ horiz_clash

                # Elves leaving row r are those whose proposals were NOT blocked
                out_n = valid_n[r - 1]
                out_s = valid_s[r + 1]
                out_w = valid_w << 1
                out_e = valid_e >> 1

                movers_out = out_n | out_s | out_w | out_e
                movers_in = valid_n[r] | valid_s[r] | valid_w | valid_e

                if movers_out or movers_in:
                    any_moved = True
                    new_row = (curr & ~movers_out) | movers_in
                    rows[r] = new_row
                    if new_row:
                        if r < next_min_r:
                            next_min_r = r
                        if r > next_max_r:
                            next_max_r = r

            min_r = next_min_r
            max_r = next_max_r

            if round_num == 10:
                while rows[min_r] == 0:
                    min_r += 1
                while rows[max_r] == 0:
                    max_r -= 1
                col_union = 0
                for r in range(min_r, max_r + 1):
                    col_union |= rows[r]
                min_c = (col_union & -col_union).bit_length() - 1
                max_c = col_union.bit_length() - 1
                p1 = (max_r - min_r + 1) * (max_c - min_c + 1) - elf_count

            if not any_moved:
                break

        return p1, round_num
