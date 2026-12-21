import numpy as np
from functools import lru_cache
import pandas as pd
import sqlalchemy as sa
import mlbstatsapi

LRU_MAXSIZE = 10


def runners_on_binary(runners_on: np.ndarray):
    runners_on[np.logical_or(runners_on == '', runners_on == 'F')] = 0
    runners_on[runners_on != '0'] = 1
    return runners_on.astype(int)


def S_3_element(values):
    """given the positions of runners on the base paths, returns correct row in the matrix."""
    product = pow(2, values[0]) * pow(3, values[1]) * pow(5, values[2])
    S_3 = np.array([1, 2, 3, 5, 6, 10, 15, 30])
    return np.where(S_3 == product)[0]


def S_3_list(values: np.ndarray):
    products = pow(2, values[:, 0]) * pow(3, values[:, 1]) * pow(5, values[:, 2])
    S_3 = np.array([1, 2, 3, 5, 6, 10, 15, 30])
    inds = []
    for product in products:
        inds.append(np.where(S_3 == product)[0][0])
    return np.array(inds)


def play_score(outs_scores: np.ndarray):
    """Determines number of runners scoring on a given play based on each runner's destination"""
    runner_dests = outs_scores[:, [4, 5, 6, 7]]  # Destinations of batter and runners on each base
    runner_dests[runner_dests <= 3] = 0  # Ignore anyone who doesn't score
    runner_dests[runner_dests > 3] = 1  # Everyone who scores is worth 1 run
    outs_scores[:, 4] = np.sum(runner_dests, axis=1)  # Sum of scores on each play
    return outs_scores


class Guts:
    def __init__(self, engine: sa.Engine, mlb: mlbstatsapi.Mlb):
        self.__engine = engine
        self.__mlb = mlb

    def __calc_league_total_hitting(self, year:int):
        team_hitting = []
        teams = self.__mlb.get_teams(sport_id=1)
        for team in teams:
            simplehitting = (
                self.__mlb.get_team_stats(
                    team_id=team.id,
                    stats=["season", "seasonAdvanced"],
                    groups=["hitting"],
                    season=year,
                )["hitting"]["season"]
                .splits[0]
                .stat
            )
            team_hitting.append(
                {
                    "games_played": simplehitting.games_played,
                    "groundouts": simplehitting.groundouts,
                    "airouts": simplehitting.airouts,
                    "runs": simplehitting.runs,
                    "singles": simplehitting.runs
                    - simplehitting.doubles
                    - simplehitting.triples
                    - simplehitting.home_runs,
                    "doubles": simplehitting.doubles,
                    "triples": simplehitting.triples,
                    "home_runs": simplehitting.home_runs,
                    "strikeouts": simplehitting.strikeouts,
                    "base_on_balls": simplehitting.base_on_balls,
                    "intentional_walks": simplehitting.intentional_walks,
                    "hits": simplehitting.hits,
                    "hit_by_pitch": simplehitting.hit_by_pitch,
                    "stolen_bases": simplehitting.stolen_bases,
                    "caught_stealing": simplehitting.caught_stealing,
                    "ground_into_double_play": simplehitting.ground_into_double_play,
                    "ground_into_triple_play": simplehitting.ground_into_triple_play,
                    "number_of_pitches": simplehitting.number_of_pitches,
                    "plate_appearances": simplehitting.plate_appearances,
                    "total_bases": simplehitting.total_bases,
                    "rbi": simplehitting.rbi,
                    "left_on_base": simplehitting.left_on_base,
                    "sac_bunts": simplehitting.sac_bunts,
                    "sac_flies": simplehitting.sac_flies,
                    "catchers_interference": simplehitting.catchers_interference,
                }
            )
        team_hitting = pd.DataFrame(team_hitting).fillna(0)
        sum_hitting = team_hitting.sum().rename(year).to_frame().T
        sum_hitting.index.name = "year"
        return sum_hitting

    @lru_cache(maxsize=LRU_MAXSIZE)
    def league_total_hitting(self, year: int):
        try:
            query = sa.text('SELECT * FROM league_total_hitting WHERE "year" = :year;')
            df = pd.read_sql(
                query,
                params={"year": year},
                con=self.__engine,
                index_col="Season",
            )
            return df.iloc[0]
        except pd.errors.DatabaseError:
            total_hitting = self.__calc_league_total_hitting(year)
            total_hitting.to_sql(
                "league_total_hitting", self.__engine, if_exists="append", index=False
            )
            return total_hitting
    def __calc_league_total_pitching(self, year: int):
        team_pitching = []
        teams = self.__mlb.get_teams(sport_id=1)
        for team in teams:
            simple_pitching = (
                self.__mlb.get_team_stats(
                    team_id=team.id,
                    stats=["season"],
                    groups=["pitching"],
                    season=year,
                )["pitching"]["season"]
                .splits[0]
                .stat
            )
            team_pitching.append(
                {
                    "games_played": simple_pitching.games_played,
                    "groundouts": simple_pitching.groundouts,
                    "airouts": simple_pitching.airouts,
                    "runs": simple_pitching.runs,
                    "singles": simple_pitching.runs
                    - simple_pitching.doubles
                    - simple_pitching.triples
                    - simple_pitching.home_runs,
                    "doubles": simple_pitching.doubles,
                    "triples": simple_pitching.triples,
                    "home_runs": simple_pitching.home_runs,
                    "strikeouts": simple_pitching.strikeouts,
                    "base_on_balls": simple_pitching.base_on_balls,
                    "intentional_walks": simple_pitching.intentional_walks,
                    "hits": simple_pitching.hits,
                    "hit_by_pitch": simple_pitching.hit_by_pitch,
                    "stolen_bases": simple_pitching.stolen_bases,
                    "caught_stealing": simple_pitching.caught_stealing,
                    "ground_into_double_play": simple_pitching.ground_into_double_play,
                    "number_of_pitches": simple_pitching.number_of_pitches,
                    "era": simple_pitching.era,
                    "innings_pitched": simple_pitching.innings_pitched,
                    "complete_games": simple_pitching.complete_games,
                    "shutouts": simple_pitching.shutouts,
                    "strikes": simple_pitching.strikes,
                    "total_bases": simple_pitching.total_bases,
                    "rbi": simple_pitching.rbi,
                    "hit_batter": simple_pitching.hit_batsmen,
                    "balks": simple_pitching.balks,
                    "wild_pitches": simple_pitching.wild_pitches,
                    "pickoffs": simple_pitching.pickoffs,
                    "sac_bunts": simple_pitching.sac_bunts,
                    "sac_flies": simple_pitching.sac_flies,
                    "catchers_interference": simple_pitching.catchers_interference,
                    "games_finished": simple_pitching.games_finished,
                }
            )
        team_pitching = pd.DataFrame(team_pitching).fillna(0)
        sum_pitching = team_pitching.sum().rename(year).to_frame().T
        sum_pitching.index.name = "year"
        return sum_pitching

    def league_total_pitching(self, year: int):
        try:
            query = sa.text('SELECT * FROM league_total_pitching WHERE "year" = :year;')
            df = pd.read_sql(
                query,
                params={"year": year},
                con=self.__engine,
                index_col="year",
            )
            return df.iloc[0]
        except pd.errors.DatabaseError:
            total_pitching = self.__calc_league_total_pitching(year)
            total_pitching.to_sql(
                "league_total_pitching", self.__engine, if_exists="append", index=True
            )
            return total_pitching
    @lru_cache(maxsize=LRU_MAXSIZE)
    def park_factors(self, year: int):
        query = sa.text('SELECT * FROM park_factors WHERE "Season" = :year;')
        df = pd.read_sql(
            query,
            params={"year": year},
            con=self.__engine,
            index_col="Season",
        )
        if df.empty:
            raise ValueError(f"No league park factors for the {year} season")
        return df

    @lru_cache(maxsize=LRU_MAXSIZE)
    def runs_per_win(self, year: int):
        """
        Runs per win as defined by
        """
        lg_avg_pitch = self.league_avg_pitching(year)
        return 9 * (lg_avg_pitch["R"] / lg_avg_pitch["IP"]) * 1.5 + 3
