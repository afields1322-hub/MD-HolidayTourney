from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Game, Player, PlayerGameStat, Team, Tournament
from ..schemas import (
    BoxScorePlayerRow,
    BoxScoreTeam,
    BracketResponse,
    BracketSlot,
    GameDetail,
    GameSummary,
    LeaderboardRow,
    PlayerDetail,
    PlayerGameLogRow,
    TeamStanding,
)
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

    return tournament, league, standings, games, rows, player_aggs, display_names, team_totals_map


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/tournament")
def get_tournament_meta(db: Session = Depends(get_db)):
    t = _get_active_tournament(db)
    if not t:
        return {"tournament": None}
    _, league, standings, games, _, _, _, _ = build_tournament_snapshot(db, t)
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
    _, _, _, _, rows, _, _, _ = build_tournament_snapshot(db, t)

    if team_id is not None:
        rows = [r for r in rows if r.team_id == team_id]

    rows.sort(key=lambda r: (getattr(r, sort_by), r.ater, r.pts), reverse=True)

    if team_id is None:
        rows = rows[:limit]

    for idx, r in enumerate(rows, start=1):
        r.rank = idx
    return rows


@router.get("/players/{player_id}", response_model=PlayerDetail)
def get_player_detail(player_id: int, db: Session = Depends(get_db)):
    t = _get_active_tournament(db)
    if not t:
        raise HTTPException(status_code=404, detail="No active tournament")
    _, league, _, _, _, player_aggs, display_names, team_totals_map = build_tournament_snapshot(db, t)

    agg = player_aggs.get(player_id)
    if not agg:
        raise HTTPException(status_code=404, detail="Player not found")

    tt = team_totals_map[agg.team_id]
    raw_ter = compute_raw_ter(agg, tt, league)
    ater = compute_adjusted_ter(
        raw_ter, tt, championship_set=t.championship_set, championship_final=t.championship_final
    )

    stat_rows = (
        db.query(PlayerGameStat)
        .join(Game, PlayerGameStat.game_id == Game.id)
        .filter(PlayerGameStat.player_id == player_id)
        .order_by(Game.game_number.asc())
        .all()
    )

    game_log: list[PlayerGameLogRow] = []
    for s in stat_rows:
        g = s.game
        is_home = g.home_team_id == agg.team_id
        opp_name = g.away_team.name if is_home else g.home_team.name
        my_score = g.home_score if is_home else g.away_score
        opp_score = g.away_score if is_home else g.home_score
        wl = "W" if my_score > opp_score else "L"
        game_log.append(
            PlayerGameLogRow(
                game_id=g.id,
                game_number=g.game_number,
                round_label=g.round_label,
                opponent=opp_name,
                result=f"{wl} {my_score}-{opp_score}",
                fg2m=s.fg2m,
                fg2a=s.fg2a,
                fg3m=s.fg3m,
                fg3a=s.fg3a,
                ftm=s.ftm,
                fta=s.fta,
                orb=s.orb,
                drb=s.drb,
                trb=s.orb + s.drb,
                ast=s.ast,
                stl=s.stl,
                blk=s.blk,
                tov=s.tov,
                pf=s.pf,
                pts=s.pts,
            )
        )

    gp = max(tt.games_played, len(game_log), 1)
    fg_pct = round((agg.fgm / agg.fga) * 100, 1) if agg.fga > 0 else 0.0
    fg3_pct = round((agg.fg3m / agg.fg3a) * 100, 1) if agg.fg3a > 0 else 0.0
    ft_pct = round((agg.ftm / agg.fta) * 100, 1) if agg.fta > 0 else 0.0

    return PlayerDetail(
        player_id=player_id,
        display_name=display_names[player_id],
        jersey_no=agg.jersey_no,
        team_id=tt.team_id,
        team_name=tt.name,
        team_record=f"{tt.wins}-{tt.losses}",
        games_played=tt.games_played,
        ater=ater,
        ter=raw_ter,
        pts=agg.pts,
        ppg=round(agg.pts / gp, 1),
        trb=agg.trb,
        rpg=round(agg.trb / gp, 1),
        orb=agg.orb,
        drb=agg.drb,
        ast=agg.ast,
        apg=round(agg.ast / gp, 1),
        stl=agg.stl,
        blk=agg.blk,
        tov=agg.tov,
        pf=agg.pf,
        fg2m=agg.fg2m,
        fg2a=agg.fg2a,
        fg3m=agg.fg3m,
        fg3a=agg.fg3a,
        ftm=agg.ftm,
        fta=agg.fta,
        fg_pct=fg_pct,
        fg3_pct=fg3_pct,
        ft_pct=ft_pct,
        game_log=game_log,
    )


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
            home_team_id=g.home_team_id,
            away_team_id=g.away_team_id,
            home_team=g.home_team.name,
            away_team=g.away_team.name,
            home_score=g.home_score,
            away_score=g.away_score,
        )
        for g in games
    ]


@router.get("/games/{game_id}", response_model=GameDetail)
def get_game_detail(game_id: int, db: Session = Depends(get_db)):
    g = db.query(Game).filter(Game.id == game_id).first()
    if not g:
        raise HTTPException(status_code=404, detail="Game not found")

    t = g.tournament
    _, _, _, _, _, _, display_names, _ = build_tournament_snapshot(db, t)

    def _build_team_box(team: Team, prefix: str) -> BoxScoreTeam:
        p_rows = []
        for s in g.player_stats:
            if s.team_id != team.id:
                continue
            p_rows.append(
                BoxScorePlayerRow(
                    player_id=s.player_id,
                    display_name=display_names.get(s.player_id, s.player.last_name.title()),
                    jersey_no=s.player.jersey_no,
                    fg2m=s.fg2m,
                    fg2a=s.fg2a,
                    fg3m=s.fg3m,
                    fg3a=s.fg3a,
                    ftm=s.ftm,
                    fta=s.fta,
                    orb=s.orb,
                    drb=s.drb,
                    trb=s.orb + s.drb,
                    ast=s.ast,
                    stl=s.stl,
                    blk=s.blk,
                    tov=s.tov,
                    pf=s.pf,
                    pts=s.pts,
                )
            )
        p_rows.sort(key=lambda r: (r.pts, r.trb, r.ast), reverse=True)
        orb = getattr(g, f"{prefix}_orb")
        drb = getattr(g, f"{prefix}_drb")
        return BoxScoreTeam(
            team_id=team.id,
            team_name=team.name,
            score=getattr(g, f"{prefix}_score"),
            fg2m=getattr(g, f"{prefix}_fg2m"),
            fg2a=getattr(g, f"{prefix}_fg2a"),
            fg3m=getattr(g, f"{prefix}_fg3m"),
            fg3a=getattr(g, f"{prefix}_fg3a"),
            ftm=getattr(g, f"{prefix}_ftm"),
            fta=getattr(g, f"{prefix}_fta"),
            orb=orb,
            drb=drb,
            trb=orb + drb,
            ast=getattr(g, f"{prefix}_ast"),
            stl=getattr(g, f"{prefix}_stl"),
            blk=getattr(g, f"{prefix}_blk"),
            tov=getattr(g, f"{prefix}_tov"),
            pf=getattr(g, f"{prefix}_pf"),
            players=p_rows,
        )

    return GameDetail(
        id=g.id,
        game_number=g.game_number,
        round_label=g.round_label,
        is_championship=g.is_championship,
        home=_build_team_box(g.home_team, "home"),
        away=_build_team_box(g.away_team, "away"),
    )


@router.get("/bracket", response_model=BracketResponse)
def get_bracket(db: Session = Depends(get_db)):
    t = _get_active_tournament(db)
    if not t:
        return BracketResponse(
            championship_semis=[],
            championship_final=BracketSlot(slot_id="final", label="Championship", round_name="Championship"),
            third_place=BracketSlot(slot_id="third", label="3rd Place", round_name="3rd Place"),
            consolation_games=[],
            pool_games=[],
        )

    games = (
        db.query(Game)
        .filter(Game.tournament_id == t.id)
        .order_by(Game.game_number.asc())
        .all()
    )

    def _to_slot(slot_id: str, label: str, round_name: str, g: Game) -> BracketSlot:
        winner = g.home_team.name if g.home_score > g.away_score else g.away_team.name
        return BracketSlot(
            slot_id=slot_id,
            label=label,
            round_name=round_name,
            game_id=g.id,
            top_team=g.home_team.name,
            top_seed=g.home_team.code,
            top_score=g.home_score,
            bottom_team=g.away_team.name,
            bottom_seed=g.away_team.code,
            bottom_score=g.away_score,
            winner=winner,
        )

    semis: list[BracketSlot] = []
    final_slot: BracketSlot | None = None
    third_slot: BracketSlot | None = None
    consolation: list[BracketSlot] = []
    pool_games: list[GameSummary] = []

    for g in games:
        rl = g.round_label.lower()
        if g.is_championship or "championship" in rl or "1st place" in rl:
            final_slot = _to_slot("final", "Championship Game", "Championship", g)
        elif "semi" in rl:
            semis.append(_to_slot(f"semi-{len(semis)+1}", f"Semifinal {len(semis)+1}", "Semifinals", g))
        elif "3rd" in rl or "third" in rl:
            third_slot = _to_slot("third", "3rd Place Game", "3rd Place", g)
        elif any(k in rl for k in ["5th", "7th", "9th", "11th", "consolation", "placement"]):
            consolation.append(_to_slot(f"cons-{g.id}", g.round_label, "Placement", g))
        else:
            pool_games.append(
                GameSummary(
                    id=g.id,
                    game_number=g.game_number,
                    round_label=g.round_label,
                    is_championship=g.is_championship,
                    home_team_id=g.home_team_id,
                    away_team_id=g.away_team_id,
                    home_team=g.home_team.name,
                    away_team=g.away_team.name,
                    home_score=g.home_score,
                    away_score=g.away_score,
                )
            )

    # Pad Semifinals to 2 slots so NCAA bracket always renders cleanly
    while len(semis) < 2:
        idx = len(semis) + 1
        pair = "Pool A #1 vs Pool B #1" if idx == 1 else "Pool C #1 vs Pool D #1"
        semis.append(
            BracketSlot(
                slot_id=f"semi-{idx}",
                label=f"Semifinal {idx}",
                round_name="Semifinals",
                top_team=pair.split(" vs ")[0],
                bottom_team=pair.split(" vs ")[1],
            )
        )

    if not final_slot:
        s1_win = semis[0].winner or "Semifinal 1 Winner"
        s2_win = semis[1].winner or "Semifinal 2 Winner"
        final_slot = BracketSlot(
            slot_id="final",
            label="Championship Game",
            round_name="Championship",
            top_team=s1_win,
            bottom_team=s2_win,
        )

    if not third_slot:
        third_slot = BracketSlot(
            slot_id="third",
            label="3rd Place Game",
            round_name="3rd Place",
            top_team="Semifinal 1 Loser",
            bottom_team="Semifinal 2 Loser",
        )

    return BracketResponse(
        championship_semis=semis,
        championship_final=final_slot,
        third_place=third_slot,
        consolation_games=consolation,
        pool_games=pool_games,
    )
