from collections import Counter, deque
from itertools import combinations

from aoc.common.day_solver import DaySolver

# 24 right-handed 3D rotation descriptors: (ix, iy, iz, sx, sy, sz)
ROTATIONS = (
    (0, 1, 2, 1, 1, 1),
    (0, 1, 2, -1, -1, 1),
    (0, 1, 2, -1, 1, -1),
    (0, 1, 2, 1, -1, -1),
    (1, 2, 0, 1, 1, 1),
    (1, 2, 0, -1, -1, 1),
    (1, 2, 0, -1, 1, -1),
    (1, 2, 0, 1, -1, -1),
    (2, 0, 1, 1, 1, 1),
    (2, 0, 1, -1, -1, 1),
    (2, 0, 1, -1, 1, -1),
    (2, 0, 1, 1, -1, -1),
    (0, 2, 1, -1, 1, 1),
    (0, 2, 1, 1, -1, 1),
    (0, 2, 1, 1, 1, -1),
    (0, 2, 1, -1, -1, -1),
    (1, 0, 2, -1, 1, 1),
    (1, 0, 2, 1, -1, 1),
    (1, 0, 2, 1, 1, -1),
    (1, 0, 2, -1, -1, -1),
    (2, 1, 0, -1, 1, 1),
    (2, 1, 0, 1, -1, 1),
    (2, 1, 0, 1, 1, -1),
    (2, 1, 0, -1, -1, -1),
)


class Day19Solver(DaySolver):
    year = 2021
    day = 19

    def solve_puzzles(self):
        lines = self.load_all_input_lines()

        scanners = []
        cur = None
        for line in lines:
            if line.startswith('---'):
                cur = []
                scanners.append(cur)
            elif line:
                x, y, z = line.split(',')
                cur.append((int(x), int(y), int(z)))

        n = len(scanners)

        # Precompute rotation-invariant squared pairwise distance sets for each scanner
        dist_sets = []
        for pts in scanners:
            ds = {
                (x1 - x2) ** 2 + (y1 - y2) ** 2 + (z1 - z2) ** 2
                for (x1, y1, z1), (x2, y2, z2) in combinations(pts, 2)
            }
            dist_sets.append(ds)

        # BFS over scanners using pairwise distance intersection (>= 66 shared pairs = 12 beacons)
        oriented_pts = [None] * n
        oriented_pts[0] = scanners[0]
        scanner_pos = [(0, 0, 0)] * n
        unaligned = set(range(1, n))
        queue = deque([0])

        while queue and unaligned:
            ref_idx = queue.popleft()
            ref_pts = oriented_pts[ref_idx]
            ref_ds = dist_sets[ref_idx]

            matched = []
            for cand_idx in unaligned:
                # 12 overlapping beacons guarantee at least C(12, 2) = 66 shared pairwise distances
                if len(ref_ds & dist_sets[cand_idx]) < 66:
                    continue

                pos, aligned = self._align_pair(ref_pts, scanners[cand_idx])
                if pos is not None:
                    scanner_pos[cand_idx] = pos
                    oriented_pts[cand_idx] = aligned
                    matched.append(cand_idx)
                    queue.append(cand_idx)

            unaligned.difference_update(matched)

        all_beacons = set()
        for pts in oriented_pts:
            all_beacons.update(pts)

        part_1 = len(all_beacons)
        part_2 = max(
            abs(x1 - x2) + abs(y1 - y2) + abs(z1 - z2)
            for (x1, y1, z1), (x2, y2, z2) in combinations(scanner_pos, 2)
        )

        return part_1, part_2

    @staticmethod
    def _align_pair(ref_pts, cand_pts):
        for ix, iy, iz, sx, sy, sz in ROTATIONS:
            rotated = [(sx * p[ix], sy * p[iy], sz * p[iz]) for p in cand_pts]

            # Count translation offsets (rx - cx, ry - cy, rz - cz) between ~26x26 points
            counts = Counter(
                (rx - cx, ry - cy, rz - cz)
                for rx, ry, rz in ref_pts
                for cx, cy, cz in rotated
            )
            delta, best_count = counts.most_common(1)[0]
            if best_count >= 12:
                dx, dy, dz = delta
                aligned = [(cx + dx, cy + dy, cz + dz) for cx, cy, cz in rotated]
                return delta, aligned

        return None, None
