import mlbstatsapi
import os
import pathlib
import sqlalchemy as sa
from .utils import Guts
from . import pitcher
from functools import lru_cache
from pybaseball import cache, statcast_outs_above_average

cache.enable()
outs_above_average = lru_cache(maxsize=None)(statcast_outs_above_average)


class Stats:
    def __init__(self, url: sa.URL = None):
        if url is None:
            package_dir = pathlib.Path(os.__file__).parent
            path = package_dir / "awar.db"
            url = f"sqlite:///{str(path)}"
        self.engine = sa.create_engine(sa.URL(url))
        self.mlb = mlbstatsapi.Mlb()
        self.guts = Guts(self.engine)
        self.pitcher = pitcher.PitchingCalculator(self.guts, self.mlb)

    @lru_cache(maxsize=None)
    def war(self, player_id: int, season: int) -> float:
        """
        WAR Claculator

        war = pitching_war + hitting_war + fielding_war
        """

        oaa = outs_above_average(year=season)
        return (
            self.pitcher.pitching_war(player_id, season)
            + oaa[oaa["player_id"] == 677800]["outs_above_average"]
        )
