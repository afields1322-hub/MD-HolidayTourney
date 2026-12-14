from sqlalchemy.orm import Session
from .models import Game, Player, PlayerGameStat, Team, Tournament


def seed_2025_demo(db: Session) -> None:
    if db.query(Tournament).count() > 0:
        return

    t = Tournament(
        name="Mater Dei Christmas Tournament",
        year=2025,
        championship_set=True,
        championship_final=False,
    )
    db.add(t)
    db.flush()

    teams_spec = [
        ("A1", "A", "Wesclin", 3, False),
        ("A2", "A", "Highland", 7, False),
        ("A3", "A", "MEL", 11, False),
        ("B1", "B", "Central", 4, False),
        ("B2", "B", "Mascoutah", 8, False),
        ("B3", "B", "CORL", 12, False),
        ("C1", "C", "Nashville", 1, True),
        ("C2", "C", "STC West", 5, False),
        ("C3", "C", "Gibault", 9, False),
        ("D1", "D", "Mater Dei", 6, False),
        ("D2", "D", "Orchard", 1, True),
        ("D3", "D", "Fr McGivney", 10, False),
    ]
    team_map: dict[str, Team] = {}
    for code, pool, name, place, is_finalist in teams_spec:
        tm = Team(
            tournament_id=t.id,
            code=code,
            pool=pool,
            name=name,
            place=place,
            is_finalist=is_finalist,
        )
        db.add(tm)
        db.flush()
        team_map[code] = tm

    player_cache: dict[tuple[int, str, str], Player] = {}

    def _get_player(tm_id: int, jersey: str, first: str, last: str) -> Player:
        key = (tm_id, jersey, last)
        if key not in player_cache:
            p = Player(team_id=tm_id, jersey_no=jersey, first_name=first, last_name=last)
            db.add(p)
            db.flush()
            player_cache[key] = p
        return player_cache[key]

    sample_games = [
        dict(
            game_number=1, round_label="Pool Play", home="C1", away="D1",
            home_score=64, away_score=43,
            h_tot=(21, 24, 5, 12, 7, 14, 7, 14, 18, 10, 3, 9, 0),
            a_tot=(11, 20, 4, 9, 9, 13, 5, 9, 7, 1, 1, 10, 0),
            h_players=[("22", "", "RITZEL", 9, 12, 1, 2, 7, 11, 2, 3, 0, 5, 2, 1, 0, 28),
                       ("24", "", "LINKEY", 2, 2, 1, 2, 0, 2, 0, 1, 6, 0, 0, 2, 0, 7)],
            a_players=[("5", "", "PEPPENHORST", 7, 12, 0, 2, 5, 6, 0, 6, 1, 3, 0, 1, 0, 19),
                       ("12", "", "WOOMER", 8, 12, 0, 1, 2, 4, 3, 4, 1, 1, 0, 1, 0, 18)],
        ),
        dict(
            game_number=2, round_label="Semifinal 1", home="C1", away="A1",
            home_score=68, away_score=61,
            h_tot=(20, 32, 6, 14, 10, 14, 6, 16, 15, 7, 2, 7, 0),
            a_tot=(16, 26, 7, 18, 8, 11, 5, 14, 14, 5, 2, 8, 0),
            h_players=[("22", "", "RITZEL", 10, 14, 1, 3, 4, 6, 3, 4, 2, 2, 0, 1, 0, 27),
                       ("24", "", "LINKEY", 3, 4, 1, 2, 2, 2, 1, 3, 4, 2, 0, 1, 0, 11)],
            a_players=[("25", "", "RAHM", 9, 14, 2, 5, 6, 7, 3, 4, 4, 1, 1, 2, 0, 30),
                       ("30", "", "HAAR", 4, 7, 2, 5, 2, 2, 1, 4, 3, 1, 0, 2, 0, 16),
                       ("11", "", "WELLEN", 2, 4, 3, 7, 0, 0, 0, 2, 1, 1, 1, 1, 0, 13)],
        ),
        dict(
            game_number=3, round_label="Semifinal 2", home="D2", away="B1",
            home_score=71, away_score=58,
            h_tot=(23, 34, 3, 7, 16, 21, 4, 18, 15, 6, 2, 5, 0),
            a_tot=(19, 30, 5, 16, 5, 9, 7, 11, 13, 5, 3, 11, 0),
            h_players=[("23", "", "WOLF", 5, 7, 1, 2, 4, 6, 1, 2, 5, 1, 0, 0, 0, 17),
                       ("13", "", "SINCLAIR", 2, 5, 0, 0, 10, 11, 1, 5, 6, 1, 0, 1, 0, 14)],
            a_players=[("0", "", "HAAR", 2, 6, 4, 7, 4, 6, 1, 2, 2, 0, 0, 0, 0, 20),
                       ("14", "", "WIETER", 2, 7, 3, 10, 1, 3, 2, 5, 3, 2, 0, 0, 0, 14),
                       ("24", "", "BECKER", 4, 4, 0, 2, 5, 8, 4, 5, 0, 0, 0, 1, 0, 13)],
        ),
        dict(
            game_number=4, round_label="3rd Place", home="A1", away="B1",
            home_score=78, away_score=60,
            h_tot=(16, 24, 11, 23, 13, 14, 7, 13, 19, 9, 1, 10, 0),
            a_tot=(19, 30, 5, 16, 7, 11, 7, 9, 13, 5, 3, 11, 0),
            h_players=[("25", "", "RAHM", 9, 11, 0, 2, 9, 10, 4, 1, 3, 1, 0, 4, 0, 27),
                       ("30", "", "HAAR", 5, 8, 2, 4, 2, 2, 1, 2, 4, 3, 0, 1, 0, 18),
                       ("11", "", "WELLEN", 2, 2, 4, 8, 0, 0, 0, 1, 2, 3, 0, 1, 0, 16)],
            a_players=[("0", "", "HAAR", 3, 7, 3, 6, 2, 2, 0, 3, 3, 1, 0, 2, 0, 17),
                       ("14", "", "WIETER", 4, 8, 2, 6, 2, 2, 1, 4, 2, 1, 0, 1, 0, 16)],
        ),
        dict(
            game_number=5, round_label="5th Place", home="C2", away="D1",
            home_score=62, away_score=55,
            h_tot=(19, 30, 5, 16, 9, 12, 8, 14, 13, 4, 3, 8, 0),
            a_tot=(15, 28, 5, 14, 10, 14, 6, 12, 9, 3, 1, 11, 0),
            h_players=[("1", "", "GERDEMAN", 6, 9, 1, 6, 2, 2, 1, 1, 2, 0, 0, 1, 0, 17),
                       ("2", "", "EVJEN", 7, 12, 2, 2, 0, 0, 2, 4, 2, 0, 2, 2, 0, 20)],
            a_players=[("5", "", "PEPPENHORST", 8, 13, 1, 3, 4, 5, 1, 5, 2, 1, 0, 2, 0, 23),
                       ("12", "", "WOOMER", 5, 10, 0, 1, 2, 4, 2, 3, 1, 1, 0, 1, 0, 12)],
        ),
    ]

    for sg in sample_games:
        h_tm = team_map[sg["home"]]
        a_tm = team_map[sg["away"]]
        ht = sg["h_tot"]
        at = sg["a_tot"]
        g = Game(
            tournament_id=t.id,
            game_number=sg["game_number"],
            round_label=sg["round_label"],
            home_team_id=h_tm.id,
            away_team_id=a_tm.id,
            home_score=sg["home_score"],
            away_score=sg["away_score"],
            home_fg2m=ht[0], home_fg2a=ht[1], home_fg3m=ht[2], home_fg3a=ht[3],
            home_ftm=ht[4], home_fta=ht[5], home_orb=ht[6], home_drb=ht[7],
            home_ast=ht[8], home_stl=ht[9], home_blk=ht[10], home_tov=ht[11], home_pf=ht[12],
            away_fg2m=at[0], away_fg2a=at[1], away_fg3m=at[2], away_fg3a=at[3],
            away_ftm=at[4], away_fta=at[5], away_orb=at[6], away_drb=at[7],
            away_ast=at[8], away_stl=at[9], away_blk=at[10], away_tov=at[11], away_pf=at[12],
        )
        db.add(g)
        db.flush()

        for tm_id, plist in [(h_tm.id, sg["h_players"]), (a_tm.id, sg["a_players"])]:
            for row in plist:
                p = _get_player(tm_id, row[0], row[1], row[2])
                db.add(
                    PlayerGameStat(
                        game_id=g.id, player_id=p.id, team_id=tm_id,
                        fg2m=row[3], fg2a=row[4], fg3m=row[5], fg3a=row[6],
                        ftm=row[7], fta=row[8], orb=row[9], drb=row[10],
                        ast=row[11], stl=row[12], blk=row[13], tov=row[14],
                        pf=row[15], pts=row[16],
                    )
                )

    db.commit()
