from .schemas import NormalizedGamePayload, TeamBoxInput, ValidationIssue


def _validate_team(side: str, box: TeamBoxInput) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    calc_team_pts = box.fg2m * 2 + box.fg3m * 3 + box.ftm
    if box.score != calc_team_pts:
        issues.append(
            ValidationIssue(
                severity="error",
                scope=f"{side}.totals",
                message=f"{box.team_name}: Printed score ({box.score}) != 2FGM*2 + 3FGM*3 + FTM ({calc_team_pts}).",
            )
        )

    sum_pts = sum(p.pts for p in box.players)
    if box.players and sum_pts != box.score:
        issues.append(
            ValidationIssue(
                severity="warning",
                scope=f"{side}.totals",
                message=f"{box.team_name}: Sum of player points ({sum_pts}) != team score ({box.score}).",
            )
        )

    for idx, p in enumerate(box.players):
        calc_pts = p.fg2m * 2 + p.fg3m * 3 + p.ftm
        label = f"{side}.player.{idx}"
        if p.pts != calc_pts:
            issues.append(
                ValidationIssue(
                    severity="error",
                    scope=label,
                    message=f"#{p.jersey_no} {p.last_name}: PTS ({p.pts}) != 2FGM*2 + 3FGM*3 + FTM ({calc_pts}).",
                )
            )
        if p.fg2m > p.fg2a:
            issues.append(
                ValidationIssue(
                    severity="error",
                    scope=label,
                    message=f"#{p.jersey_no} {p.last_name}: 2FGM ({p.fg2m}) > 2FGA ({p.fg2a}).",
                )
            )
        if p.fg3m > p.fg3a:
            issues.append(
                ValidationIssue(
                    severity="error",
                    scope=label,
                    message=f"#{p.jersey_no} {p.last_name}: 3FGM ({p.fg3m}) > 3FGA ({p.fg3a}).",
                )
            )
        if p.ftm > p.fta:
            issues.append(
                ValidationIssue(
                    severity="error",
                    scope=label,
                    message=f"#{p.jersey_no} {p.last_name}: FTM ({p.ftm}) > FTA ({p.fta}).",
                )
            )

    return issues


def validate_game_payload(payload: NormalizedGamePayload) -> list[ValidationIssue]:
    issues = []
    issues.extend(_validate_team("home", payload.home))
    issues.extend(_validate_team("away", payload.away))
    if payload.home.score == payload.away.score:
        issues.append(
            ValidationIssue(
                severity="error",
                scope="game",
                message="Final score cannot be a tie in basketball.",
            )
        )
    return issues
