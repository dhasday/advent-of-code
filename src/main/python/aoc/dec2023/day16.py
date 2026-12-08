from aoc.common.day_solver import DaySolver

class Day16Solver(DaySolver):
    year = 2023
    day = 16

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        rows = len(lines)
        cols = len(lines[0])
        stride = cols + 2
        total_cells = (rows + 2) * stride

        # Build a padded 1D grid with '#' border to eliminate bounds checks
        grid = ['#'] * total_cells
        for r, line in enumerate(lines, start=1):
            base = r * stride + 1
            for c, ch in enumerate(line):
                grid[base + c] = ch

        # Directions: 0 = North, 1 = East, 2 = South, 3 = West
        deltas = (-stride, 1, stride, -1)
        reflect = {
            '/': ((1,), (0,), (3,), (2,)),
            '\\': ((3,), (2,), (1,), (0,)),
            '|': ((0,), (0, 2), (2,), (0, 2)),
            '-': ((1, 3), (1,), (1, 3), (3,)),
        }

        # Precompute straight-line jumps from every state = (pos << 2) | d
        # next_states[state] -> tuple of outgoing packed states
        # segment_cells[state] -> tuple of flat cell indices energized along that segment
        next_states = [()] * (total_cells * 4)
        segment_cells = [()] * (total_cells * 4)

        for r in range(1, rows + 1):
            for c in range(1, cols + 1):
                start_pos = r * stride + c
                for d in range(4):
                    state = (start_pos << 2) | d
                    step = deltas[d]
                    curr = start_pos
                    cells = []

                    # Walk straight until hitting a deflecting object or the '#' border
                    while True:
                        ch = grid[curr]
                        if ch == '#':
                            next_states[state] = ()
                            segment_cells[state] = tuple(cells)
                            break

                        cells.append(curr)
                        if ch == '.' or (ch == '-' and (d == 1 or d == 3)) or (ch == '|' and (d == 0 or d == 2)):
                            curr += step
                            continue

                        # Hit a mirror or perpendicular splitter: record outgoing states
                        out = []
                        for nd in reflect[ch][d]:
                            npos = curr + deltas[nd]
                            if grid[npos] != '#':
                                out.append((npos << 2) | nd)
                        next_states[state] = tuple(out)
                        segment_cells[state] = tuple(cells)
                        break

        def trace(init_state, skipped_starts):
            seen_state = bytearray(total_cells * 4)
            energized = bytearray(total_cells)
            stack = [init_state]
            seen_state[init_state] = 1

            while stack:
                st = stack.pop()
                for cell in segment_cells[st]:
                    energized[cell] = 1

                outs = next_states[st]
                if not outs:
                    # Beam exited through the last energized cell; prune its reverse border entry
                    last_cell = segment_cells[st][-1]
                    exit_dir = st & 3
                    opp_dir = exit_dir ^ 2
                    skipped_starts.add((last_cell << 2) | opp_dir)
                else:
                    for nst in outs:
                        if not seen_state[nst]:
                            seen_state[nst] = 1
                            stack.append(nst)

            return energized.count(1)

        skipped = set()
        top_left = (1 * stride + 1) << 2 | 1
        ans_one = trace(top_left, skipped)
        ans_two = ans_one

        starts = []
        for r in range(1, rows + 1):
            starts.append(((r * stride + 1) << 2) | 1)
            starts.append(((r * stride + cols) << 2) | 3)
        for c in range(1, cols + 1):
            starts.append(((1 * stride + c) << 2) | 2)
            starts.append(((rows * stride + c) << 2) | 0)

        for st in starts:
            if st in skipped:
                continue
            val = trace(st, skipped)
            if val > ans_two:
                ans_two = val

        return ans_one, ans_two
