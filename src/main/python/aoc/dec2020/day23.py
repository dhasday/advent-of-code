from aoc.common.day_solver import DaySolver

INPUT = '247819356'


class Day23Solver(DaySolver):
    year = 2020
    day = 23

    def solve_puzzles(self):
        initial = [int(ch) for ch in INPUT]

        # Part 1: 9 cups, 100 moves
        cups_p1 = self._run_cups(initial, max_cup=9, moves=100)
        ans_one = []
        cur = cups_p1[1]
        while cur != 1:
            ans_one.append(str(cur))
            cur = cups_p1[cur]

        # Part 2: 1,000,000 cups, 10,000,000 moves
        cups_p2 = self._run_cups(initial, max_cup=1_000_000, moves=10_000_000)
        first = cups_p2[1]
        ans_two = first * cups_p2[first]

        return ''.join(ans_one), ans_two

    @staticmethod
    def _run_cups(initial, max_cup, moves):
        # Build flat 1-indexed next-cup pointer array: cups[label] = next_label
        cups = list(range(1, max_cup + 2))
        for i in range(len(initial) - 1):
            cups[initial[i]] = initial[i + 1]

        head = initial[0]
        if max_cup > len(initial):
            cups[max_cup] = head
            cups[initial[-1]] = len(initial) + 1
        else:
            cups[initial[-1]] = head

        # Inline the entire simulation into local variables to eliminate 10M method calls
        for _ in range(moves):
            p1 = cups[head]
            p2 = cups[p1]
            p3 = cups[p2]

            # Splice out p1 -> p2 -> p3
            nxt_head = cups[p3]
            cups[head] = nxt_head

            # Find destination label without allocating a tuple
            dest = head - 1 if head > 1 else max_cup
            while dest == p1 or dest == p2 or dest == p3:
                dest = dest - 1 if dest > 1 else max_cup

            # Insert p1 -> p2 -> p3 immediately after dest
            cups[p3] = cups[dest]
            cups[dest] = p1
            head = nxt_head

        return cups
