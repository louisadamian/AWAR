import mlbstatsapi
import os
import pathlib
import sqlalchemy as sa

from . import fielding
from .utils import Guts
from .pitcher import PitchingCalculator
from functools import lru_cache


class Stats:
    def __init__(self, url: sa.URL = None):
        if url is None:
            package_dir = pathlib.Path(os.__file__).parent
            path = package_dir / "awar.db"
            url = f"sqlite:///{str(path)}"
        self.engine = sa.create_engine(sa.URL(url))
        self.mlb = mlbstatsapi.Mlb()
        self.guts = Guts(self.engine)
        self.pitcher = PitchingCalculator(self.guts, self.mlb)

    @lru_cache(maxsize=None)
    def war(self, player_id: int, year: int) -> float:
        """
        WAR Claculator

        war = pitching_war + hitting_war + fielding_war
        """

        return self.pitcher.pitching_war(player_id, year) + (
            fielding.player_frv(player_id, year)+)
