from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Tournament(Base):
    __tablename__ = "tournaments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    championship_set: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    championship_final: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    teams: Mapped[list["Team"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")
    games: Mapped[list["Game"]] = relationship(back_populates="tournament", cascade="all, delete-orphan")


class Team(Base):
    __tablename__ = "teams"
    __table_args__ = (UniqueConstraint("tournament_id", "code", name="uq_team_code"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    tournament_id: Mapped[int] = mapped_column(ForeignKey("tournaments.id"), nullable=False)
    code: Mapped[str] = mapped_column(String(10), nullable=False)  # e.g. A1, B2, D1
    pool: Mapped[str] = mapped_column(String(10), nullable=False)  # A, B, C, D
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    place: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 1..12 when known
    is_finalist: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    tournament: Mapped["Tournament"] = relationship(back_populates="teams")
    players: Mapped[list["Player"]] = relationship(back_populates="team", cascade="all, delete-orphan")


class Player(Base):
    __tablename__ = "players"
    __table_args__ = (UniqueConstraint("team_id", "jersey_no", "last_name", name="uq_player_team"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), nullable=False)
    jersey_no: Mapped[str] = mapped_column(String(10), default="", nullable=False)
    first_name: Mapped[str] = mapped_column(String(60), default="", nullable=False)
    last_name: Mapped[str] = mapped_column(String(60), nullable=False)

    team: Mapped["Team"] = relationship(back_populates="players")
    game_stats: Mapped[list["PlayerGameStat"]] = relationship(
        back_populates="player", cascade="all, delete-orphan"
    )


class Game(Base):
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    tournament_id: Mapped[int] = mapped_column(ForeignKey("tournaments.id"), nullable=False)
    game_number: Mapped[int] = mapped_column(Integer, nullable=False)
    round_label: Mapped[str] = mapped_column(String(40), default="Pool Play", nullable=False)
    is_championship: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    home_team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), nullable=False)
    away_team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), nullable=False)
    home_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    away_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Team-level totals per game (captured directly from stat sheet for exact baselines)
    home_fg2m: Mapped[int] = mapped_column(Integer, default=0)
    home_fg2a: Mapped[int] = mapped_column(Integer, default=0)
    home_fg3m: Mapped[int] = mapped_column(Integer, default=0)
    home_fg3a: Mapped[int] = mapped_column(Integer, default=0)
    home_ftm: Mapped[int] = mapped_column(Integer, default=0)
    home_fta: Mapped[int] = mapped_column(Integer, default=0)
    home_orb: Mapped[int] = mapped_column(Integer, default=0)
    home_drb: Mapped[int] = mapped_column(Integer, default=0)
    home_ast: Mapped[int] = mapped_column(Integer, default=0)
    home_stl: Mapped[int] = mapped_column(Integer, default=0)
    home_blk: Mapped[int] = mapped_column(Integer, default=0)
    home_tov: Mapped[int] = mapped_column(Integer, default=0)
    home_pf: Mapped[int] = mapped_column(Integer, default=0)

    away_fg2m: Mapped[int] = mapped_column(Integer, default=0)
    away_fg2a: Mapped[int] = mapped_column(Integer, default=0)
    away_fg3m: Mapped[int] = mapped_column(Integer, default=0)
    away_fg3a: Mapped[int] = mapped_column(Integer, default=0)
    away_ftm: Mapped[int] = mapped_column(Integer, default=0)
    away_fta: Mapped[int] = mapped_column(Integer, default=0)
    away_orb: Mapped[int] = mapped_column(Integer, default=0)
    away_drb: Mapped[int] = mapped_column(Integer, default=0)
    away_ast: Mapped[int] = mapped_column(Integer, default=0)
    away_stl: Mapped[int] = mapped_column(Integer, default=0)
    away_blk: Mapped[int] = mapped_column(Integer, default=0)
    away_tov: Mapped[int] = mapped_column(Integer, default=0)
    away_pf: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    tournament: Mapped["Tournament"] = relationship(back_populates="games")
    home_team: Mapped["Team"] = relationship(foreign_keys=[home_team_id])
    away_team: Mapped["Team"] = relationship(foreign_keys=[away_team_id])
    player_stats: Mapped[list["PlayerGameStat"]] = relationship(
        back_populates="game", cascade="all, delete-orphan"
    )


class PlayerGameStat(Base):
    __tablename__ = "player_game_stats"
    __table_args__ = (UniqueConstraint("game_id", "player_id", name="uq_game_player"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    game_id: Mapped[int] = mapped_column(ForeignKey("games.id"), nullable=False)
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"), nullable=False)
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), nullable=False)

    fg2m: Mapped[int] = mapped_column(Integer, default=0)
    fg2a: Mapped[int] = mapped_column(Integer, default=0)
    fg3m: Mapped[int] = mapped_column(Integer, default=0)
    fg3a: Mapped[int] = mapped_column(Integer, default=0)
    ftm: Mapped[int] = mapped_column(Integer, default=0)
    fta: Mapped[int] = mapped_column(Integer, default=0)
    orb: Mapped[int] = mapped_column(Integer, default=0)
    drb: Mapped[int] = mapped_column(Integer, default=0)
    ast: Mapped[int] = mapped_column(Integer, default=0)
    stl: Mapped[int] = mapped_column(Integer, default=0)
    blk: Mapped[int] = mapped_column(Integer, default=0)
    tov: Mapped[int] = mapped_column(Integer, default=0)
    pf: Mapped[int] = mapped_column(Integer, default=0)
    pts: Mapped[int] = mapped_column(Integer, default=0)

    game: Mapped["Game"] = relationship(back_populates="player_stats")
    player: Mapped["Player"] = relationship(back_populates="game_stats")
