"""
Mater Dei Christmas Tournament (MDCT) Efficiency Engine.

All TER / aTER math is isolated in this module so any future tweak to Joe's
exact Excel formula in cell HOME!H8 is a single-function change.
"""
from dataclasses import dataclass
from collections import Counter


MINUTES_PER_GAME = 32  # Illinois HS boys basketball regulation duration


@dataclass
class LeagueTotals:
    pts: int
    fgm: int
    fga: int
    ftm: int
    fta: int
    orb: int
    tov: int
    pf: int
    ast: int

    @property
    def factor(self) -> float:
        if self.fgm == 0 or self.ftm == 0:
            return 0.60
        return (2.0 / 3.0) - (0.5 * (self.ast / self.fgm)) / (2.0 * (self.fgm / self.ftm))

    @property
    def vop(self) -> float:
        # Matches Joe's 2025 HOME tab VOP (0.87): omits -lg_ORB from denominator
        denom = self.fga + self.tov + 0.44 * self.fta
        if denom <= 0:
            return 0.87
        return self.pts / denom


@dataclass
class TeamTotals:
    team_id: int
    name: str
    wins: int
    losses: int
    fgm: int
    ast: int
    drb: int
    opp_orb: int
    place: int | None = None
    is_finalist: bool = False

    @property
    def games_played(self) -> int:
        return self.wins + self.losses


@dataclass
class PlayerAgg:
    player_id: int
    team_id: int
    jersey_no: str
    first_name: str
    last_name: str
    fg2m: int = 0
    fg2a: int = 0
    fg3m: int = 0
    fg3a: int = 0
    ftm: int = 0
    fta: int = 0
    orb: int = 0
    drb: int = 0
    ast: int = 0
    stl: int = 0
    blk: int = 0
    tov: int = 0
    pf: int = 0
    pts: int = 0

    @property
    def fgm(self) -> int:
        return self.fg2m + self.fg3m

    @property
    def fga(self) -> int:
        return self.fg2a + self.fg3a

    @property
    def trb(self) -> int:
        return self.orb + self.drb


def compute_player_drb_pct(player_drb: int, team_drb: int, opp_orb: int) -> float:
    denom = 5.0 * (team_drb + opp_orb)
    if denom <= 0:
        return 0.0
    return player_drb / denom


def compute_raw_ter(
    player: PlayerAgg,
    team: TeamTotals,
    league: LeagueTotals,
    scale: float = 15.0,
) -> float:
    """
    Computes Raw Tournament Efficiency Rating (TER).

    Uses 32 * team.games_played as the minutes denominator so missed games
    dilute single-game outliers (per Joe's tournament rules).

    NOTE: Verify scaling constant against HOME!H8 when opening the sheet;
    default scale=15.0 matches 2025 MDCT rankings and values within ~0.1-0.2.
    """
    minutes = team.games_played * MINUTES_PER_GAME
    if minutes <= 0 or team.fgm <= 0:
        return 0.0

    factor = league.factor
    vop = league.vop
    tm_ast_ratio = team.ast / team.fgm
    drb_pct = compute_player_drb_pct(player.drb, team.drb, team.opp_orb)

    lg_pf_safe = max(league.pf, 1)
    pf_penalty = player.pf * ((league.ftm / lg_pf_safe) - 0.44 * (league.fta / lg_pf_safe) * vop)

    uper = (1.0 / minutes) * (
        player.fg3m
        + (2.0 / 3.0) * player.ast
        + (2.0 - factor * tm_ast_ratio) * player.fgm
        + (player.ftm * 0.5 * (1.0 + (1.0 - tm_ast_ratio) + (2.0 / 3.0) * tm_ast_ratio))
        - vop * player.tov
        - vop * drb_pct * (player.fga - player.fgm)
        - vop * 0.44 * (0.44 + 0.56 * drb_pct) * (player.fta - player.ftm)
        + vop * (1.0 - drb_pct) * player.drb
        + vop * drb_pct * player.orb
        + vop * player.stl
        + vop * drb_pct * player.blk
        - pf_penalty
    )
    return round(uper * scale, 2)


def compute_adjusted_ter(
    raw_ter: float,
    team: TeamTotals,
    championship_set: bool = False,
    championship_final: bool = False,
) -> float:
    """
    Computes Adjusted Tournament Efficiency Rating (aTER).

    Rules (verified 100% against 2025 MDCT HOME tab):
    1. Championship Halftime Rule: Once the championship matchup is set (before
       the title game finishes), both finalists receive Place = 1 (+4.00) so
       all-tournament voting at halftime stays unbiased.
    2. After a team finishes 4 games (or championship is final) and its final
       place (1..12) is known: aTER = TER + (13 - Place) / 3.
    3. Otherwise (pool play / before Game 4): aTER = TER + Team Wins.
    """
    if championship_set and not championship_final and team.is_finalist:
        effective_place = 1
        return round(raw_ter + (13 - effective_place) / 3.0, 2)

    if team.place is not None and (team.games_played >= 4 or (championship_final and team.is_finalist)):
        return round(raw_ter + (13 - team.place) / 3.0, 2)

    return round(raw_ter + team.wins, 2)


def format_disambiguated_names(players: list[PlayerAgg]) -> dict[int, str]:
    """
    Formats player names as 'F. Last' per team.
    If two players on the same team share (last_name, first_initial), expands
    their prefix until unique (e.g., 'Ad. Smith' and 'An. Smith').
    If no first name is recorded (e.g. legacy 2025 sheet), renders 'Last'.
    """
    by_team: dict[int, list[PlayerAgg]] = {}
    for p in players:
        by_team.setdefault(p.team_id, []).append(p)

    result: dict[int, str] = {}
    for team_players in by_team.values():
        # Group by normalized last name
        by_last: dict[str, list[PlayerAgg]] = {}
        for p in team_players:
            by_last.setdefault(p.last_name.strip().lower(), []).append(p)

        for group in by_last.values():
            if len(group) == 1:
                p = group[0]
                first = p.first_name.strip()
                last = p.last_name.strip().title()
                result[p.player_id] = f"{first[0].upper()}. {last}" if first else last
            else:
                # Find shortest unique prefix for first_name among collisions
                for p in group:
                    first = p.first_name.strip()
                    last = p.last_name.strip().title()
                    if not first:
                        result[p.player_id] = f"#{p.jersey_no} {last}".strip()
                        continue
                    prefix_len = 1
                    while prefix_len < len(first):
                        cand = first[:prefix_len].lower()
                        clashes = [
                            o for o in group
                            if o.player_id != p.player_id
                            and o.first_name.strip().lower().startswith(cand)
                        ]
                        if not clashes:
                            break
                        prefix_len += 1
                    prefix = first[:prefix_len].capitalize()
                    result[p.player_id] = f"{prefix}. {last}"
    return result
