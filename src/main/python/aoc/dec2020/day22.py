from collections import deque
from itertools import islice
from aoc.common.day_solver import DaySolver

class Day22Solver(DaySolver):
    year = 2020
    day = 22

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        raw_p1 = []
        raw_p2 = []
        target = raw_p1
        for line in lines:
            if not line:
                target = raw_p2
            elif line[0].isdigit():
                target.append(int(line))

        # Part 1: Standard Combat
        p1_deck = deque(raw_p1)
        p2_deck = deque(raw_p2)
        while p1_deck and p2_deck:
            c1 = p1_deck.popleft()
            c2 = p2_deck.popleft()
            if c1 > c2:
                p1_deck.append(c1)
                p1_deck.append(c2)
            else:
                p2_deck.append(c2)
                p2_deck.append(c1)

        winner_p1 = p1_deck if p1_deck else p2_deck
        ans_one = sum(i * card for i, card in enumerate(reversed(winner_p1), start=1))

        # Part 2: Recursive Combat with early Player 1 dominance pruning
        p1_rec = deque(raw_p1)
        p2_rec = deque(raw_p2)
        w2 = self._play_recursive(p1_rec, p2_rec, is_root=True)
        winner_p2 = p1_rec if w2 == 1 else p2_rec
        ans_two = sum(i * card for i, card in enumerate(reversed(winner_p2), start=1))

        return ans_one, ans_two

    def _play_recursive(self, p1, p2, is_root=False):
        # Sub-game pruning: If Player 1 holds the highest card and it exceeds the combined deck size,
        # Player 1 can never lose that card nor trigger a sub-game with it, guaranteeing a P1 win.
        if not is_root:
            max_1 = max(p1)
            max_2 = max(p2)
            if max_1 > max_2 and max_1 > len(p1) + len(p2) - 2:
                return 1

        seen = set()

        while p1 and p2:
            # Cards are integers 1..50, so bytes(deck) is an exact, ultra-fast C-level hash key
            state = (bytes(p1), bytes(p2))
            if state in seen:
                return 1
            seen.add(state)

            c1 = p1.popleft()
            c2 = p2.popleft()

            if len(p1) >= c1 and len(p2) >= c2:
                sub_p1 = deque(islice(p1, c1))
                sub_p2 = deque(islice(p2, c2))
                winner = self._play_recursive(sub_p1, sub_p2, is_root=False)
            else:
                winner = 1 if c1 > c2 else 2

            if winner == 1:
                p1.append(c1)
                p1.append(c2)
            else:
                p2.append(c2)
                p2.append(c1)

        return 1 if p1 else 2

Day22Solver().print_results()