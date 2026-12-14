from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Game, Player, PlayerGameStat, Team, Tournament
from ..schemas import GameSummary, LeaderboardRow, TeamStanding
from ..scoring import (
    LeagueTotals,
    PlayerAgg,
    TeamTotals,
    compute_adjusted_ter,
    compute_raw_ter,
    format_disambiguated_names,
)

router = APIRouter(prefix="/api", tags=["public"])


def _get_active_tournament(db: Session) -> Tournament | None:
    return db.query(Tournament).order_by(Tournament.year.desc()).first()


def build_tournament_snapshot(db: Session, tournament: Tournament):
    teams = db.query(Team).filter(Team.tournament_id == tournament.id).all()
    games = (
        db.query(Game)
        .filter(Game.tournament_id == tournament.id)
        .order_by(Game.game_number.asc())
        .all()
    )
    players = (
        db.query(Player)
        .join(Team, Player.team_id == Team.id)
        .filter(Team.tournament_id == tournament.id)
        .all()
    )
    stats = (
        db.query(PlayerGameStat)
        .join(Game, PlayerGameStat.game_id == Game.id)
        .filter(Game.tournament_id == tournament.id)
        .all()
    )

    # Aggregate team & league totals from Games
    team_acc = {
        t.id: {
            "wins": 0, "losses": 0, "pts_for": 0, "pts_against": 0,
            "fgm": 0, "fga": 0, "ftm": 0, "fta": 0, "orb": 0, "drb": 0,
            "ast": 0, "tov": 0, "pf": 0, "opp_orb": 0,
        }
        for t in teams
    }

    for g in games:
        h = team_acc[g.home_team_id]
        a = team_acc[g.away_team_id]

        if g.home_score > g.away_score:
            h["wins"] += 1
            a["losses"] += 1
        elif g.away_score > g.home_score:
            a["wins"] += 1
            h["losses"] += 1

        h["pts_for"] += g.home_score
        h["pts_against"] += g.away_score
        h["fgm"] += g.home_fg2m + g.home_fg3m
        h["fga"] += g.home_fg2a + g.home_fg3a
        h["ftm"] += g.home_ftm
        h["fta"] += g.home_fta
        h["orb"] += g.home_orb
        h["drb"] += g.home_drb
        h["ast"] += g.home_ast
        h["tov"] += g.home_tov
        h["pf"] += g.home_pf
        h["opp_orb"] += g.away_orb

        a["pts_for"] += g.away_score
        a["pts_against"] += g.home_score
        a["fgm"] += g.away_fg2m + g.away_fg3m
        a["fga"] += g.away_fg2a + g.away_fg3a
        a["ftm"] += g.away_ftm
        a["fta"] += g.away_fta
        a["orb"] += g.away_orb
        a["drb"] += g.away_drb
        a["ast"] += g.away_ast
        a["tov"] += g.away_tov
        a["pf"] += g.away_pf
        a["opp_orb"] += g.home_orb

    league = LeagueTotals(
        pts=sum(v["pts_for"] for v in team_acc.values()),
        fgm=sum(v["fgm"] for v in team_acc.values()),
        fga=sum(v["fga"] for v in team_acc.values()),
        ftm=sum(v["ftm"] for v in team_acc.values()),
        fta=sum(v["fta"] for v in team_acc.values()),
        orb=sum(v["orb"] for v in team_acc.values()),
        tov=sum(v["tov"] for v in team_acc.values()),
        pf=max(sum(v["pf"] for v in team_acc.values()), 1),
        ast=sum(v["ast"] for v in team_acc.values()),
    )

    team_totals_map: dict[int, TeamTotals] = {}
    standings: list[TeamStanding] = []
    for t in teams:
        v = team_acc[t.id]
        tt = TeamTotals(
            team_id=t.id,
            name=t.name,
            wins=v["wins"],
            losses=v["losses"],
            fgm=v["fgm"],
            ast=v["ast"],
            drb=v["drb"],
            opp_orb=v["opp_orb"],
            place=t.place,
            is_finalist=t.is_finalist,
        )
        team_totals_map[t.id] = tt
        standings.append(
            TeamStanding(
                team_id=t.id,
                code=t.code,
                pool=t.pool,
                name=t.name,
                wins=v["wins"],
                losses=v["losses"],
                games_played=v["wins"] + v["losses"],
                pts_for=v["pts_for"],
                pts_against=v["pts_against"],
                place=t.place,
                is_finalist=t.is_finalist,
            )
        )

    # Aggregate player stats
    player_aggs: dict[int, PlayerAgg] = {
        p.id: PlayerAgg(
            player_id=p.id,
            team_id=p.team_id,
            jersey_no=p.jersey_no,
            first_name=p.first_name,
            last_name=p.last_name,
        )
        for p in players
    }
    for s in stats:
        agg = player_aggs.get(s.player_id)
        if not agg:
            continue
        agg.fg2m += s.fg2m
        agg.fg2a += s.fg2a
        agg.fg3m += s.fg3m
        agg.fg3a += s.fg3a
        agg.ftm += s.ftm
        agg.fta += s.fta
        agg.orb += s.orb
        agg.drb += s.drb
        agg.ast += s.ast
        agg.stl += s.stl
        agg.blk += s.blk
        agg.tov += s.tov
        agg.pf += s.pf
        agg.pts += s.pts

    display_names = format_disambiguated_names(list(player_aggs.values()))

    rows: list[LeaderboardRow] = []
    for p_id, agg in player_aggs.items():
        tt = team_totals_map[agg.team_id]
        raw_ter = compute_raw_ter(agg, tt, league)
        ater = compute_adjusted_ter(
            raw_ter,
            tt,
            championship_set=tournament.championship_set,
            championship_final=tournament.championship_final,
        )
        rows.append(
            LeaderboardRow(
                rank=0,
                player_id=p_id,
                display_name=display_names[p_id],
                jersey_no=agg.jersey_no,
                team_id=tt.team_id,
                team_name=tt.name,
                team_record=f"{tt.wins}-{tt.losses}",
                games_played=tt.games_played,
                ater=ater,
                ter=raw_ter,
                pts=agg.pts,
                trb=agg.trb,
                ast=agg.ast,
                stl=agg.stl,
                blk=agg.blk,
                tov=agg.tov,
            )
        )

    return tournament, league, standings, games, rows


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/tournament")
def get_tournament_meta(db: Session = Depends(get_db)):
    t = _get_active_tournament(db)
    if not t:
        return {"tournament": None}
    _, league, standings, games, _ = build_tournament_snapshot(db, t)
    return {
        "id": t.id,
        "name": t.name,
        "year": t.year,
        "championship_set": t.championship_set,
        "championship_final": t.championship_final,
        "games_logged": len(games),
        "baselines": {
            "vop": round(league.vop, 2),
            "factor": round(league.factor, 2),
            "lg_pts": league.pts,
        },
        "standings": standings,
    }


@router.get("/leaderboard", response_model=list[LeaderboardRow])
def get_leaderboard(
    sort_by: str = Query("ater", pattern="^(ater|ter|pts|trb|ast|stl|blk|tov)$"),
    team_id: int | None = Query(None),
    limit: int = Query(25, ge=1, le=200),
    db: Session = Depends(get_db),
):
    t = _get_active_tournament(db)
    if not t:
        return []
    _, _, _, _, rows = build_tournament_snapshot(db, t)

    if team_id is not None:
        rows = [r for r in rows if r.team_id == team_id]

    rows.sort(key=lambda r: (getattr(r, sort_by), r.ater, r.pts), reverse=True)

    # When viewing all teams, cap to top N (20 or 25); when filtered to a school, show full roster
    if team_id is None:
        rows = rows[:limit]

    for idx, r in enumerate(rows, start=1):
        r.rank = idx
    return rows


@router.get("/games", response_model=list[GameSummary])
def get_games(db: Session = Depends(get_db)):
    t = _get_active_tournament(db)
    if not t:
        return []
    games = (
        db.query(Game)
        .filter(Game.tournament_id == t.id)
        .order_by(Game.game_number.desc())
        .all()
    )
    return [
        GameSummary(
            id=g.id,
            game_number=g.game_number,
            round_label=g.round_label,
            is_championship=g.is_championship,
            home_team=g.home_team.name,
            away_team=g.away_team.name,
            home_score=g.home_score,
            away_score=g.away_score,
        )
        for g in games
    ]
