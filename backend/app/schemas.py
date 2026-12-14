from pydantic import BaseModel, Field


class PlayerStatInput(BaseModel):
    jersey_no: str = ""
    first_name: str = ""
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


class TeamBoxInput(BaseModel):
    team_name: str
    score: int = 0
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
    players: list[PlayerStatInput] = Field(default_factory=list)


class NormalizedGamePayload(BaseModel):
    game_number: int = 1
    round_label: str = "Pool Play"
    is_championship: bool = False
    home: TeamBoxInput
    away: TeamBoxInput


class ValidationIssue(BaseModel):
    severity: str
    scope: str
    message: str


class OCRReviewResponse(BaseModel):
    game: NormalizedGamePayload
    issues: list[ValidationIssue]
    source: str = "photo_ocr"


class LeaderboardRow(BaseModel):
    rank: int
    player_id: int
    display_name: str
    jersey_no: str
    team_id: int
    team_name: str
    team_record: str
    games_played: int
    ater: float
    ter: float
    pts: int
    trb: int
    ast: int
    stl: int
    blk: int
    tov: int


class TeamStanding(BaseModel):
    team_id: int
    code: str
    pool: str
    name: str
    wins: int
    losses: int
    games_played: int
    pts_for: int
    pts_against: int
    place: int | None
    is_finalist: bool


class GameSummary(BaseModel):
    id: int
    game_number: int
    round_label: str
    is_championship: bool
    home_team_id: int
    away_team_id: int
    home_team: str
    away_team: str
    home_score: int
    away_score: int


class PlayerGameLogRow(BaseModel):
    game_id: int
    game_number: int
    round_label: str
    opponent: str
    result: str  # e.g. "W 64-43"
    fg2m: int
    fg2a: int
    fg3m: int
    fg3a: int
    ftm: int
    fta: int
    orb: int
    drb: int
    trb: int
    ast: int
    stl: int
    blk: int
    tov: int
    pf: int
    pts: int


class PlayerDetail(BaseModel):
    player_id: int
    display_name: str
    jersey_no: str
    team_id: int
    team_name: str
    team_record: str
    games_played: int
    ater: float
    ter: float
    pts: int
    ppg: float
    trb: int
    rpg: float
    orb: int
    drb: int
    ast: int
    apg: float
    stl: int
    blk: int
    tov: int
    pf: int
    fg2m: int
    fg2a: int
    fg3m: int
    fg3a: int
    ftm: int
    fta: int
    fg_pct: float
    fg3_pct: float
    ft_pct: float
    game_log: list[PlayerGameLogRow]


class BoxScorePlayerRow(BaseModel):
    player_id: int
    display_name: str
    jersey_no: str
    fg2m: int
    fg2a: int
    fg3m: int
    fg3a: int
    ftm: int
    fta: int
    orb: int
    drb: int
    trb: int
    ast: int
    stl: int
    blk: int
    tov: int
    pf: int
    pts: int


class BoxScoreTeam(BaseModel):
    team_id: int
    team_name: str
    score: int
    fg2m: int
    fg2a: int
    fg3m: int
    fg3a: int
    ftm: int
    fta: int
    orb: int
    drb: int
    trb: int
    ast: int
    stl: int
    blk: int
    tov: int
    pf: int
    players: list[BoxScorePlayerRow]


class GameDetail(BaseModel):
    id: int
    game_number: int
    round_label: str
    is_championship: bool
    home: BoxScoreTeam
    away: BoxScoreTeam


class BracketSlot(BaseModel):
    slot_id: str
    label: str
    round_name: str
    game_id: int | None = None
    top_team: str = "TBD"
    top_seed: str = ""
    top_score: int | None = None
    bottom_team: str = "TBD"
    bottom_seed: str = ""
    bottom_score: int | None = None
    winner: str | None = None


class BracketResponse(BaseModel):
    championship_semis: list[BracketSlot]
    championship_final: BracketSlot
    third_place: BracketSlot
    consolation_games: list[BracketSlot]
    pool_games: list[GameSummary]


class TournamentStatusUpdate(BaseModel):
    championship_set: bool | None = None
    championship_final: bool | None = None
    finalist_team_ids: list[int] | None = None
    team_places: dict[int, int | None] | None = None
