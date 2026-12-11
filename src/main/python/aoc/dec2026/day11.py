from dataclasses import dataclass
from typing import Optional

from aoc.common.day_solver import DaySolver


@dataclass(frozen=True)
class Instruction:
    is_reflection: bool
    value: int
    condition: Optional[str] = None
    comp_value: Optional[int] = None

    @classmethod
    def from_line(cls, line: str) -> "Instruction":
        parts = line.split()
        op1, op, op2 = parts[2], parts[3], parts[4]

        if op1 == "acc":
            val = int(op2)
            is_reflection = False
            value = val if op == "+" else -val
        else:
            val = int(op1)
            is_reflection = op == "-"
            value = val

        condition = parts[7] if len(parts) == 9 else None
        comp_value = int(parts[8]) if len(parts) == 9 else None

        return cls(is_reflection, value, condition, comp_value)


class Day11Solver(DaySolver):
    year = 2026
    day = 11

    def setup(self):
        lines = self.load_all_input_lines()
        self.instructions = [Instruction.from_line(line) for line in lines]

    def solve_puzzle_one(self):
        acc = 2026
        for inst in self.instructions:
            if inst.condition == "<" and acc >= inst.comp_value:
                continue
            if inst.condition == ">" and acc <= inst.comp_value:
                continue

            acc = (inst.value - acc) if inst.is_reflection else (acc + inst.value)
        return acc

    def solve_puzzle_two(self):
        targets = [(2026, 2026)]
        for instruction in reversed(self.instructions):
            targets = self._reverse_instruction(instruction, targets)

        return sum(high - low + 1 for low, high in targets)

    def _reverse_instruction(self, instruction, targets):
        next_targets = []

        for low, high in targets:
            if instruction.is_reflection:
                prev_target = instruction.value - high, instruction.value - low
            else:
                prev_target = low - instruction.value, high - instruction.value

            if not instruction.condition:
                next_targets.append(prev_target)
                continue

            if instruction.condition == ">":
                if prev_target[1] > instruction.comp_value:
                    next_targets.append((max(prev_target[0], instruction.comp_value + 1), prev_target[1]))
                if low <= instruction.comp_value:
                    next_targets.append((low, min(high, instruction.comp_value)))
            else:
                if prev_target[0] < instruction.comp_value:
                    next_targets.append((prev_target[0], min(prev_target[1], instruction.comp_value - 1)))
                if high >= instruction.comp_value:
                    next_targets.append((max(low, instruction.comp_value), high))

        return self._reduce_targets(next_targets)

    def _reduce_targets(self, targets):
        if not targets:
            return []

        targets.sort()
        merged = [targets[0]]

        for next_low, next_high in targets[1:]:
            prev_low, prev_high = merged[-1]

            if next_low <= prev_high + 1:
                merged[-1] = prev_low, max(prev_high, next_high)
            else:
                merged.append((next_low, next_high))
        return merged
