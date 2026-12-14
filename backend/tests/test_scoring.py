from app.scoring import (
    LeagueTotals,
    PlayerAgg,
    TeamTotals,
    compute_adjusted_ter,
    compute_raw_ter,
    format_disambiguated_names,
)
from app.schemas import NormalizedGamePayload, PlayerStatInput, TeamBoxInput
from app.validation import validate_game_payload


def test_2025_baselines_and_ater_rules():
    league = LeagueTotals(
        pts=2257, fgm=832, fga=1820, ftm=391, fta=584, orb=318, tov=509, pf=1, ast=455
    )
    assert round(league.factor, 2) == 0.60
    assert round(league.vop, 2) == 0.87

    nashville = TeamTotals(
        team_id=1, name="Nashville", wins=3, losses=0,
        fgm=80, ast=48, drb=46, opp_orb=18, place=1, is_finalist=True
    )
    ritzel = PlayerAgg(
        player_id=1, team_id=1, jersey_no="22", first_name="", last_name="RITZEL",
        fg2m=31, fg2a=42, fg3m=3, fg3a=8, ftm=12, fta=18,
        orb=8, drb=10, ast=4, stl=7, blk=2, tov=3, pf=0, pts=83
    )

    ter = compute_raw_ter(ritzel, nashville, league)
    assert abs(ter - 12.84) < 0.25

    # Pool play: TER + Wins
    assert compute_adjusted_ter(12.84, nashville, championship_set=False) == 15.84
    # Championship halftime rule: both finalists get Place 1 (+4.00)
    assert compute_adjusted_ter(12.84, nashville, championship_set=True, championship_final=False) == 16.84

    # 3rd place finish after 4 games: TER + (13 - 3) / 3 = +3.33
    wesclin = TeamTotals(
        team_id=2, name="Wesclin", wins=3, losses=1,
        fgm=85, ast=48, drb=54, opp_orb=28, place=3, is_finalist=False
    )
    assert compute_adjusted_ter(12.46, wesclin) == 15.79


def test_name_disambiguation():
    players = [
        PlayerAgg(player_id=1, team_id=10, jersey_no="4", first_name="Adam", last_name="Smith"),
        PlayerAgg(player_id=2, team_id=10, jersey_no="5", first_name="Andrew", last_name="Smith"),
        PlayerAgg(player_id=3, team_id=10, jersey_no="12", first_name="Lucas", last_name="Haar"),
        PlayerAgg(player_id=4, team_id=20, jersey_no="0", first_name="Ben", last_name="Smith"),
    ]
    names = format_disambiguated_names(players)
    assert names[1] == "Ad. Smith"
    assert names[2] == "An. Smith"
    assert names[3] == "L. Haar"
    assert names[4] == "B. Smith"


def test_box_score_validation_catches_ocr_math_error():
    payload = NormalizedGamePayload(
        game_number=1,
        home=TeamBoxInput(
            team_name="Mater Dei",
            score=50,
            fg2m=15, fg2a=30, fg3m=5, fg3a=12, ftm=5, fta=8,
            players=[
                PlayerStatInput(jersey_no="5", last_name="PEPPENHORST", fg2m=5, fg2a=10, fg3m=1, fg3a=3, ftm=2, fta=2, pts=99)
            ],
        ),
        away=TeamBoxInput(team_name="Nashville", score=60, fg2m=20, fg2a=35, fg3m=4, fg3a=10, ftm=8, fta=10),
    )
    issues = validate_game_payload(payload)
    assert any("PTS (99) !=" in i.message for i in issues)
