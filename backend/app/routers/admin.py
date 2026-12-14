import csv
import io
from fastapi import APIRouter, Depends, File, Header, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..adapters.photo_ocr import PhotoOCRAdapter
from ..config import settings
from ..database import get_db
from ..models import Game, Player, PlayerGameStat, Team, Tournament
from ..schemas import (
    NormalizedGamePayload,
    OCRReviewResponse,
    TeamBoxInput,
    TournamentStatusUpdate,
)
from ..validation import validate_game_payload
from .public import _get_active_tournament, build_tournament_snapshot

router = APIRouter(prefix="/api/admin", tags=["admin"])


def require_pin(x_admin_pin: str = Header(default="")):
    if x_admin_pin != settings.admin_pin:
        raise HTTPException(status_code=401, detail="Invalid admin PIN")


def _resolve_team(db: Session, tournament_id: int, team_name: str) -> Team:
    teams = db.query(Team).filter(Team.tournament_id == tournament_id).all()
    target = team_name.strip().lower()
    for t in teams:
        if t.name.lower() == target or target in t.name.lower() or t.name.lower() in target:
            return t
    raise HTTPException(
        status_code=400,
        detail=f"Team '{team_name}' not found in active tournament. Check spelling in review screen.",
    )


def _upsert_player(db: Session, team_id: int, jersey_no: str, first_name: str, last_name: str) -> Player:
    p = (
        db.query(Player)
        .filter(
            Player.team_id == team_id,
            Player.jersey_no == jersey_no.strip(),
            Player.last_name.ilike(last_name.strip()),
        )
        .first()
    )
    if p:
        if first_name.strip() and not p.first_name:
            p.first_name = first_name.strip()
        return p
    p = Player(
        team_id=team_id,
        jersey_no=jersey_no.strip(),
        first_name=first_name.strip(),
        last_name=last_name.strip().upper(),
    )
    db.add(p)
    db.flush()
    return p


@router.post("/verify-pin", dependencies=[Depends(require_pin)])
def verify_pin():
    return {"ok": True}


@router.post("/ocr", response_model=OCRReviewResponse, dependencies=[Depends(require_pin)])
async def ocr_stat_sheet(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    t = _get_active_tournament(db)
    if not t:
        raise HTTPException(status_code=404, detail="No active tournament found")

    team_names = [tm.name for tm in db.query(Team).filter(Team.tournament_id == t.id).all()]
    raw = await file.read()
    mime_type = file.content_type or "image/jpeg"

    try:
        adapter = PhotoOCRAdapter()
        payload = adapter.extract(raw, mime_type, team_names)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OCR extraction failed: {exc}")

    issues = validate_game_payload(payload)
    return OCRReviewResponse(game=payload, issues=issues, source=adapter.source_name)


@router.post("/games/validate", dependencies=[Depends(require_pin)])
def validate_game(payload: NormalizedGamePayload):
    return {"issues": validate_game_payload(payload)}


@router.post("/games", dependencies=[Depends(require_pin)])
def publish_game(payload: NormalizedGamePayload, db: Session = Depends(get_db)):
    t = _get_active_tournament(db)
    if not t:
        raise HTTPException(status_code=404, detail="No active tournament found")

    home_team = _resolve_team(db, t.id, payload.home.team_name)
    away_team = _resolve_team(db, t.id, payload.away.team_name)

    game = Game(
        tournament_id=t.id,
        game_number=payload.game_number,
        round_label=payload.round_label,
        is_championship=payload.is_championship,
        home_team_id=home_team.id,
        away_team_id=away_team.id,
        home_score=payload.home.score,
        away_score=payload.away.score,
        home_fg2m=payload.home.fg2m,
        home_fg2a=payload.home.fg2a,
        home_fg3m=payload.home.fg3m,
        home_fg3a=payload.home.fg3a,
        home_ftm=payload.home.ftm,
        home_fta=payload.home.fta,
        home_orb=payload.home.orb,
        home_drb=payload.home.drb,
        home_ast=payload.home.ast,
        home_stl=payload.home.stl,
        home_blk=payload.home.blk,
        home_tov=payload.home.tov,
        home_pf=payload.home.pf,
        away_fg2m=payload.away.fg2m,
        away_fg2a=payload.away.fg2a,
        away_fg3m=payload.away.fg3m,
        away_fg3a=payload.away.fg3a,
        away_ftm=payload.away.ftm,
        away_fta=payload.away.fta,
        away_orb=payload.away.orb,
        away_drb=payload.away.drb,
        away_ast=payload.away.ast,
        away_stl=payload.away.stl,
        away_blk=payload.away.blk,
        away_tov=payload.away.tov,
        away_pf=payload.away.pf,
    )
    db.add(game)
    db.flush()

    def _save_players(team_id: int, box: TeamBoxInput):
        for ps in box.players:
            player = _upsert_player(db, team_id, ps.jersey_no, ps.first_name, ps.last_name)
            db.add(
                PlayerGameStat(
                    game_id=game.id,
                    player_id=player.id,
                    team_id=team_id,
                    fg2m=ps.fg2m,
                    fg2a=ps.fg2a,
                    fg3m=ps.fg3m,
                    fg3a=ps.fg3a,
                    ftm=ps.ftm,
                    fta=ps.fta,
                    orb=ps.orb,
                    drb=ps.drb,
                    ast=ps.ast,
                    stl=ps.stl,
                    blk=ps.blk,
                    tov=ps.tov,
                    pf=ps.pf,
                    pts=ps.pts,
                )
            )

    _save_players(home_team.id, payload.home)
    _save_players(away_team.id, payload.away)

    # Auto-update championship final places when the title game is published
    if payload.is_championship:
        t.championship_set = True
        t.championship_final = True
        home_team.is_finalist = True
        away_team.is_finalist = True
        if payload.home.score > payload.away.score:
            home_team.place = 1
            away_team.place = 2
        else:
            away_team.place = 1
            home_team.place = 2

    db.commit()
    return {"status": "published", "game_id": game.id}


@router.put("/tournament", dependencies=[Depends(require_pin)])
def update_tournament_status(body: TournamentStatusUpdate, db: Session = Depends(get_db)):
    t = _get_active_tournament(db)
    if not t:
        raise HTTPException(status_code=404, detail="No active tournament found")

    if body.championship_set is not None:
        t.championship_set = body.championship_set
    if body.championship_final is not None:
        t.championship_final = body.championship_final
    if body.finalist_team_ids is not None:
        for team in db.query(Team).filter(Team.tournament_id == t.id).all():
            team.is_finalist = team.id in body.finalist_team_ids
    if body.team_places is not None:
        for team_id, place in body.team_places.items():
            team = db.query(Team).filter(Team.id == team_id, Team.tournament_id == t.id).first()
            if team:
                team.place = place

    db.commit()
    return {"ok": True}


@router.get("/export.csv", dependencies=[Depends(require_pin)])
def export_leaderboard_csv(db: Session = Depends(get_db)):
    t = _get_active_tournament(db)
    if not t:
        raise HTTPException(status_code=404, detail="No active tournament found")

    _, _, _, _, rows = build_tournament_snapshot(db, t)
    rows.sort(key=lambda r: (r.ater, r.ter), reverse=True)

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Rank", "Player", "No.", "School", "Record", "aTER", "TER", "PTS", "TRB", "AST", "STL", "BLK", "TOV"])
    for idx, r in enumerate(rows, start=1):
        writer.writerow([idx, r.display_name, r.jersey_no, r.team_name, r.team_record, f"{r.ater:.2f}", f"{r.ter:.2f}", r.pts, r.trb, r.ast, r.stl, r.blk, r.tov])

    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=MDCT_{t.year}_stats.csv"},
    )
