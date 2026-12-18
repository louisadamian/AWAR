from pybaseball.statcast_fielding import statcast_fielding_run_value
from .utils import Guts


def __get_frv_season(year: int):
    return statcast_fielding_run_value(year, "all", 0)


def player_frv(player_id: int, year: int):
    frv = __get_frv_season(year)
    return frv[frv["id"] == player_id].copy()


class Fielding:
    def __init__(self, guts: Guts):
        self.guts = guts

    def fielding_wins(self, player_id: int, year: int):
        """
        Player fielding wins in a given season
        """
        return player_frv(player_id, year) * self.guts.runs_per_win(year)
