from aoc.common.day_solver import DaySolver

class Day12Solver(DaySolver):
    year = 2023
    day = 12

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        total_p1 = 0
        total_p2 = 0

        for line in lines:
            seq, parts_str = line.split(' ')
            parts = [int(p) for p in parts_str.split(',')]

            total_p1 += self._count_arrangements(seq, parts)
            total_p2 += self._count_arrangements('?'.join([seq] * 5), parts * 5)

        return total_p1, total_p2

    @staticmethod
    def _count_arrangements(seq, parts):
        # Collapse consecutive '.' and strip leading/trailing '.'
        clean_seq = '.'.join(s for s in seq.split('.') if s)
        n = len(clean_seq)
        m = len(parts)

        # Minimum space needed for groups from p_idx..m-1
        min_rem = [0] * (m + 1)
        acc = 0
        for p_idx in range(m - 1, -1, -1):
            acc += parts[p_idx]
            min_rem[p_idx] = acc + (m - 1 - p_idx)

        if n < min_rem[0]:
            return 0

        # Next mandatory '#' at or after index i
        next_hash = [n] * (n + 2)
        last_h = n
        for i in range(n - 1, -1, -1):
            if clean_seq[i] == '#':
                last_h = i
            next_hash[i] = last_h

        # Cache valid placement masks per unique group size `g` (avoids 5x duplicate work in Part 2)
        can_place_by_len = {}
        for g in set(parts):
            row = bytearray(n)
            for i in range(n - g + 1):
                if '.' not in clean_seq[i:i + g]:
                    if i + g == n or clean_seq[i + g] != '#':
                        row[i] = 1
            can_place_by_len[g] = row

        # Bottom-up rolling DP: dp[s_idx] = arrangements for remaining groups starting at s_idx
        dp = [0] * (n + 2)
        for s_idx in range(n + 2):
            if next_hash[s_idx] == n:
                dp[s_idx] = 1

        for p_idx in range(m - 1, -1, -1):
            g = parts[p_idx]
            can_start = can_place_by_len[g]
            rem_needed = min_rem[p_idx]
            next_dp = [0] * (n + 2)

            # Evaluate backwards so we can accumulate suffix sums in O(1) per position!
            # Notice: when clean_seq[i] != '#', next_dp[i] = next_dp[i + 1] + (dp[i + g + 1] if can_start[i] else 0)
            max_s = n - rem_needed
            for i in range(max_s, -1, -1):
                ways = 0
                if can_start[i]:
                    ways += dp[i + g + 1]
                if clean_seq[i] != '#':
                    ways += next_dp[i + 1]
                next_dp[i] = ways

            dp = next_dp

        return dp[0]
