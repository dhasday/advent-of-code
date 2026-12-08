from aoc.common import helpers
from aoc.common.day_solver import DaySolver

TRIANGULAR = tuple(i * (i - 1) // 2 for i in range(34))


class Blueprint:
    def __init__(self, line):
        values = [int(v) for v in helpers.ALL_NUMBERS_REGEX.findall(line)]
        self.id = values[0]

        self.ore_cost = values[1]
        self.clay_cost = values[2]
        self.obs_ore, self.obs_clay = values[3], values[4]
        self.geo_ore, self.geo_obs = values[5], values[6]

        self.max_ore = max(self.ore_cost, self.clay_cost, self.obs_ore, self.geo_ore)
        self.max_clay = self.obs_clay
        self.max_obs = self.geo_obs

    def get_max_geodes(self, total_time):
        ore_cost = self.ore_cost
        clay_cost = self.clay_cost
        obs_ore, obs_clay = self.obs_ore, self.obs_clay
        geo_ore, geo_obs = self.geo_ore, self.geo_obs
        max_ore, max_clay, max_obs = self.max_ore, self.max_clay, self.max_obs

        best = 0
        # Map packed state -> max geodes already achieved at or above this state
        seen = {}

        def dfs(t, ob, cb, bb, ore, clay, obs, geodes):
            nonlocal best
            if geodes > best:
                best = geodes

            if t <= 1:
                return

            # Tighter upper bound: subtract ramp-up turns if we still lack obs_bot or clay_bot
            eff_t = t
            if bb == 0:
                eff_t -= 2 if cb == 0 else 1
            if eff_t <= 1 or geodes + TRIANGULAR[eff_t] <= best:
                return

            # Clamp resources to the maximum amount that can ever be spent in `t` minutes
            rem1 = t - 1
            max_usable_ore = max_ore * rem1 - ob * (rem1 - 1) if ob < max_ore else max_ore
            max_usable_clay = max_clay * rem1 - cb * (rem1 - 1) if cb < max_clay else max_clay
            max_usable_obs = max_obs * rem1 - bb * (rem1 - 1) if bb < max_obs else max_obs

            if ore > max_usable_ore:
                ore = max_usable_ore
            if clay > max_usable_clay:
                clay = max_usable_clay
            if obs > max_usable_obs:
                obs = max_usable_obs

            # Pack state into a single integer key for O(1) memo pruning
            key = (
                (t << 48)
                | (ob << 42)
                | (cb << 36)
                | (bb << 30)
                | (ore << 20)
                | (clay << 10)
                | obs
            )
            prev_geodes = seen.get(key, -1)
            if prev_geodes >= geodes:
                return
            seen[key] = geodes

            # 1. Build Geode robot
            if bb > 0:
                w_ore = 0 if ore >= geo_ore else (geo_ore - ore + ob - 1) // ob
                w_obs = 0 if obs >= geo_obs else (geo_obs - obs + bb - 1) // bb
                dt = (w_ore if w_ore > w_obs else w_obs) + 1
                if dt < t:
                    rem = t - dt
                    dfs(
                        rem, ob, cb, bb,
                        ore + ob * dt - geo_ore,
                        clay + cb * dt,
                        obs + bb * dt - geo_obs,
                        geodes + rem,
                    )
                    # If we can build a Geode robot right now (dt == 1) and already have
                    # enough ore/obs income to build one every turn, no other build can beat this
                    if dt == 1 and ob >= geo_ore and bb >= geo_obs:
                        return

            # 2. Build Obsidian robot
            if bb < max_obs and cb > 0 and t > 2:
                w_ore = 0 if ore >= obs_ore else (obs_ore - ore + ob - 1) // ob
                w_clay = 0 if clay >= obs_clay else (obs_clay - clay + cb - 1) // cb
                dt = (w_ore if w_ore > w_clay else w_clay) + 1
                if dt < t:
                    dfs(
                        t - dt, ob, cb, bb + 1,
                        ore + ob * dt - obs_ore,
                        clay + cb * dt - obs_clay,
                        obs + bb * dt,
                        geodes,
                    )

            # 3. Build Clay robot
            if cb < max_clay and t > 3:
                w_ore = 0 if ore >= clay_cost else (clay_cost - ore + ob - 1) // ob
                dt = w_ore + 1
                if dt < t:
                    dfs(
                        t - dt, ob, cb + 1, bb,
                        ore + ob * dt - clay_cost,
                        clay + cb * dt,
                        obs + bb * dt,
                        geodes,
                    )

            # 4. Build Ore robot
            if ob < max_ore and t > 2:
                w_ore = 0 if ore >= ore_cost else (ore_cost - ore + ob - 1) // ob
                dt = w_ore + 1
                if dt < t:
                    dfs(
                        t - dt, ob + 1, cb, bb,
                        ore + ob * dt - ore_cost,
                        clay + cb * dt,
                        obs + bb * dt,
                        geodes,
                    )

        dfs(total_time, 1, 0, 0, 0, 0, 0, 0)
        return best


class Day19Solver(DaySolver):
    year = 2022
    day = 19

    def solve_puzzles(self):
        lines = self.load_all_input_lines()
        blueprints = [Blueprint(line) for line in lines]

        p1 = sum(b.id * b.get_max_geodes(24) for b in blueprints)

        p2 = 1
        for blueprint in blueprints[:3]:
            p2 *= blueprint.get_max_geodes(32)

        return p1, p2
