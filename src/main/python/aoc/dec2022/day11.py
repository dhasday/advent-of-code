import math
from aoc.common.day_solver import DaySolver


class Day11Solver(DaySolver):
    year = 2022
    day = 11

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        monkeys_data = []
        for i in range(0, len(lines), 7):
            op_str = lines[i + 2].split('=')[1].strip()
            # Compile the lambda once into bytecode instead of calling eval() on every item
            op_fn = eval(f"lambda old: {op_str}")
            divisor = int(lines[i + 3].split(' ')[-1])
            if_true = int(lines[i + 4].split(' ')[-1])
            if_false = int(lines[i + 5].split(' ')[-1])
            items = [int(v) for v in lines[i + 1].split(':')[1].split(',')]
            monkeys_data.append((op_fn, divisor, if_true, if_false, items))

        p1 = self._simulate(monkeys_data, rounds=20, divide_by_three=True)
        p2 = self._simulate(monkeys_data, rounds=10_000, divide_by_three=False)
        return p1, p2

    @staticmethod
    def _simulate(monkeys_data, rounds, divide_by_three):
        num_monkeys = len(monkeys_data)
        items_lists = [list(m[4]) for m in monkeys_data]
        counts = [0] * num_monkeys
        lcm = math.lcm(*(m[1] for m in monkeys_data))

        # Unpack monkey rules into parallel tuples for fast local indexing
        ops = [m[0] for m in monkeys_data]
        divs = [m[1] for m in monkeys_data]
        t_targets = [m[2] for m in monkeys_data]
        f_targets = [m[3] for m in monkeys_data]

        if divide_by_three:
            for _ in range(rounds):
                for idx in range(num_monkeys):
                    items = items_lists[idx]
                    if not items:
                        continue
                    items_lists[idx] = []
                    counts[idx] += len(items)

                    op = ops[idx]
                    div = divs[idx]
                    t_list = items_lists[t_targets[idx]]
                    f_list = items_lists[f_targets[idx]]

                    for worry in items:
                        new_worry = op(worry) // 3
                        if new_worry % div == 0:
                            t_list.append(new_worry)
                        else:
                            f_list.append(new_worry)
        else:
            for _ in range(rounds):
                for idx in range(num_monkeys):
                    items = items_lists[idx]
                    if not items:
                        continue
                    items_lists[idx] = []
                    counts[idx] += len(items)

                    op = ops[idx]
                    div = divs[idx]
                    t_list = items_lists[t_targets[idx]]
                    f_list = items_lists[f_targets[idx]]

                    for worry in items:
                        new_worry = op(worry) % lcm
                        if new_worry % div == 0:
                            t_list.append(new_worry)
                        else:
                            f_list.append(new_worry)

        counts.sort(reverse=True)
        return counts[0] * counts[1]
