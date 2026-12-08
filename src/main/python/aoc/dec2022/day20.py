from aoc.common.day_solver import DaySolver

class Day20Solver(DaySolver):
    year = 2022
    day = 20

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        raw_values = [int(line) for line in lines]

        p1 = self._decrypt(raw_values, key=1, iterations=1)
        p2 = self._decrypt(raw_values, key=811589153, iterations=10)
        return p1, p2

    @staticmethod
    def _decrypt(raw_values, key, iterations):
        n = len(raw_values)
        mod = n - 1
        values = [v * key for v in raw_values]
        # Precompute normalized forward shifts in [0, n - 2]
        shifts = [v % mod for v in values]

        # Partition indices 0..n-1 into small buckets of ~75 elements for O(sqrt(N)) pop/insert
        bucket_size = 75
        buckets = [
            list(range(start, min(start + bucket_size, n)))
            for start in range(0, n, bucket_size)
        ]
        # Track which bucket currently contains each original index `i`
        loc = [i // bucket_size for i in range(n)]

        for _ in range(iterations):
            for i in range(n):
                shift = shifts[i]
                if shift == 0:
                    continue

                # 1. Locate and remove item `i` from its current bucket
                b_idx = loc[i]
                bucket = buckets[b_idx]
                pos_in_bucket = bucket.index(i)
                bucket.pop(pos_in_bucket)

                # 2. Compute global target index in the (n - 1)-element circular list
                global_pos = pos_in_bucket
                for k in range(b_idx):
                    global_pos += len(buckets[k])

                target_pos = (global_pos + shift) % mod

                # 3. Walk buckets to find the destination bucket and local offset
                acc = 0
                dest_b = 0
                num_buckets = len(buckets)
                while dest_b < num_buckets - 1:
                    b_len = len(buckets[dest_b])
                    if acc + b_len > target_pos:
                        break
                    acc += b_len
                    dest_b += 1

                dest_bucket = buckets[dest_b]
                dest_bucket.insert(target_pos - acc, i)
                loc[i] = dest_b

                # Rebalance only if a bucket grows past 2x bucket_size
                if len(dest_bucket) > bucket_size * 2:
                    mid = len(dest_bucket) // 2
                    right_half = dest_bucket[mid:]
                    del dest_bucket[mid:]
                    buckets.insert(dest_b + 1, right_half)
                    # Update loc for moved items and shifted bucket indices
                    for idx_after in range(dest_b + 1, len(buckets)):
                        for item in buckets[idx_after]:
                            loc[item] = idx_after

        # Flatten final order and sum the 1000th, 2000th, and 3000th values after 0
        final_order = [item for bucket in buckets for item in bucket]
        zero_orig = raw_values.index(0)
        zero_pos = final_order.index(zero_orig)

        return sum(values[final_order[(zero_pos + offset) % n]] for offset in (1000, 2000, 3000))
