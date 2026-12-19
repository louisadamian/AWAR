from mlbstatsapi import Mlb
from functools import lru_cache
from awar import utils


class Offensive:
    def __init__(self, mlb: Mlb, engine, guts: utils.Guts):
        self.mlb = mlb
        self.engine = engine
        self.guts = guts

    def run_sb(self, _year: int = 2000) -> float:
        return 0.2

    def run_cs(self, year: int):
        lg_avg = self.guts.league_total_hitting(year)
        return -2 * lg_avg["runs"] / lg_avg["outs"] + 0.075

    @lru_cache(maxsize=10)
    def league_wsb(self, year: int):
        league = self.guts.league_total_hitting(year)
        (
            league["stolen_bases"] * self.run_sb(year)
            + league["caught_stealing"]
            + self.run_cs(year)
        ) / (
            league["singles"]
            + league["base_on_balls"]
            + league["hit_by_pitch"]
            - league["intentional_walks"]
        )

    def wsb(self, player_id: int, year: int):
        hitting = (
            self.mlb.get_player_stats(
                player_id, stats=["season", "seasonAdvanced"], groups=["hitting"], season=year
            )["hitting"]["season"]
            .splits[0]
            .stat
        )
        singles = hitting.hits - hitting.triples - hitting.doubles - hitting.home_runs
        hitting.stolen_bases * self.run_sb(year) + hitting.caught_stealing * self.run_cs(year) / (
            singles + hitting.base_on_balls + hitting.hit_by_pitch - hitting.intentional_walks
        )
