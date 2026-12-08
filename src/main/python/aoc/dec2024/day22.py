from aoc.common.day_solver import DaySolver

class Day22Solver(DaySolver):
    year = 2024
    day = 22

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        # 4 deltas of 5 bits each (delta + 9 in 0..18) fit inside a 20-bit integer (0..1048575)
        table_size = 1 << 20
        all_deltas = [0] * table_size
        seen_buyer = [0] * table_size

        total_p1 = 0

        for buyer_id, line in enumerate(lines, start=1):
            s = int(line)
            prev_p = s % 10
            key = 0

            # First 3 steps warm up the 4-delta rolling window
            for _ in range(3):
                s = ((s << 6) ^ s) & 0xFFFFFF
                s = ((s >> 5) ^ s) & 0xFFFFFF
                s = ((s << 11) ^ s) & 0xFFFFFF
                p = s % 10
                key = ((key << 5) | (p - prev_p + 9)) & 0xFFFFF
                prev_p = p

            # Remaining 1997 steps score unique 4-delta sequences
            for _ in range(1997):
                s = ((s << 6) ^ s) & 0xFFFFFF
                s = ((s >> 5) ^ s) & 0xFFFFFF
                s = ((s << 11) ^ s) & 0xFFFFFF
                p = s % 10
                key = ((key << 5) | (p - prev_p + 9)) & 0xFFFFF
                prev_p = p

                if seen_buyer[key] != buyer_id:
                    seen_buyer[key] = buyer_id
                    all_deltas[key] += p

            total_p1 += s

        return total_p1, max(all_deltas)
