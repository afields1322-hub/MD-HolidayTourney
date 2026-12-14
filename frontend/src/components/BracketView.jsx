import React, { useEffect, useState } from "react";
import { fetchBracket } from "../api";

function MatchupCard({ slot, onSelectGame, highlight = false }) {
  const clickable = Boolean(slot.game_id);
  const topWon = slot.winner && slot.winner === slot.top_team;
  const botWon = slot.winner && slot.winner === slot.bottom_team;

  return (
    <div
      onClick={() => clickable && onSelectGame?.(slot.game_id)}
      className={`w-60 rounded-xl border transition-all ${
        highlight
          ? "border-columbia-400 bg-mdnavy-800/90 shadow-[0_0_20px_rgba(117,178,221,0.18)]"
          : "border-mdnavy-700 bg-mdnavy-900/90"
      } ${clickable ? "cursor-pointer hover:border-columbia-300 hover:bg-mdnavy-800" : "opacity-80"}`}
    >
      <div className="flex items-center justify-between px-3 py-1.5 border-b border-mdnavy-700/80 text-[10px] font-bold uppercase tracking-wider text-columbia-300">
        <span>{slot.label}</span>
        {clickable ? (
          <span className="text-columbia-400">Box Score →</span>
        ) : (
          <span className="text-slate-500">Upcoming</span>
        )}
      </div>

      {/* Top Team */}
      <div
        className={`flex items-center justify-between px-3 py-2 text-xs sm:text-sm border-b border-mdnavy-800/80 ${
          topWon ? "font-bold text-white bg-columbia-500/10" : "text-slate-300"
        }`}
      >
        <div className="flex items-center gap-2 truncate">
          {slot.top_seed && (
            <span className="text-[10px] font-mono text-columbia-400">{slot.top_seed}</span>
          )}
          <span className="truncate">{slot.top_team}</span>
        </div>
        <span className="tabular-nums font-bold ml-2">
          {slot.top_score !== null ? slot.top_score : "-"}
        </span>
      </div>

      {/* Bottom Team */}
      <div
        className={`flex items-center justify-between px-3 py-2 text-xs sm:text-sm ${
          botWon ? "font-bold text-white bg-columbia-500/10" : "text-slate-300"
        }`}
      >
        <div className="flex items-center gap-2 truncate">
          {slot.bottom_seed && (
            <span className="text-[10px] font-mono text-columbia-400">{slot.bottom_seed}</span>
          )}
          <span className="truncate">{slot.bottom_team}</span>
        </div>
        <span className="tabular-nums font-bold ml-2">
          {slot.bottom_score !== null ? slot.bottom_score : "-"}
        </span>
      </div>
    </div>
  );
}

export default function BracketView({ standings = [], refreshKey, onSelectGame }) {
  const [bracket, setBracket] = useState(null);

  useEffect(() => {
    fetchBracket().then(setBracket).catch(console.error);
  }, [refreshKey]);

  if (!bracket) {
    return <div className="py-10 text-center text-sm text-slate-400">Loading bracket...</div>;
  }

  return (
    <div className="space-y-8">
      {/* NCAA-Style Championship Bracket */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-sm font-bold uppercase tracking-wider text-columbia-300">
            Championship Bracket
          </h2>
          <span className="text-[11px] text-slate-400">Tap any final game for full box score</span>
        </div>

        <div className="overflow-x-auto pb-4">
          <div className="inline-flex items-center gap-6 min-w-max px-1">
            {/* Column 1: Semifinals */}
            <div className="flex flex-col gap-6">
              <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400 text-center">
                Semifinals
              </div>
              {bracket.championship_semis.map((slot) => (
                <MatchupCard key={slot.slot_id} slot={slot} onSelectGame={onSelectGame} />
              ))}
            </div>

            {/* Connector lines */}
            <div className="hidden sm:flex flex-col items-center justify-center h-44">
              <div className="w-6 h-32 border-y-2 border-r-2 border-columbia-500/50 rounded-r-lg" />
            </div>

            {/* Column 2: Championship + 3rd Place */}
            <div className="flex flex-col gap-6">
              <div className="text-[11px] font-bold uppercase tracking-wider text-columbia-300 text-center">
                Title &amp; 3rd Place
              </div>
              <MatchupCard
                slot={bracket.championship_final}
                onSelectGame={onSelectGame}
                highlight
              />
              <MatchupCard slot={bracket.third_place} onSelectGame={onSelectGame} />
            </div>
          </div>
        </div>
      </div>

      {/* Consolation / Placement Games */}
      {bracket.consolation_games.length > 0 && (
        <div>
          <h2 className="text-sm font-bold uppercase tracking-wider text-columbia-300 mb-3">
            Placement Games
          </h2>
          <div className="flex flex-wrap gap-3">
            {bracket.consolation_games.map((slot) => (
              <MatchupCard key={slot.slot_id} slot={slot} onSelectGame={onSelectGame} />
            ))}
          </div>
        </div>
      )}

      {/* Pool Standings */}
      <div>
        <h2 className="text-sm font-bold uppercase tracking-wider text-columbia-300 mb-3">
          Pool Standings
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {["A", "B", "C", "D"].map((pool) => {
            const poolTeams = standings
              .filter((t) => t.pool === pool)
              .sort((a, b) => b.wins - a.wins || (a.place ?? 99) - (b.place ?? 99));
            return (
              <div
                key={pool}
                className="rounded-xl border border-mdnavy-700/80 bg-mdnavy-900/70 p-3"
              >
                <div className="text-xs font-bold uppercase tracking-wider text-columbia-400 mb-2">
                  Pool {pool}
                </div>
                <div className="space-y-1.5">
                  {poolTeams.map((t) => (
                    <div key={t.team_id} className="flex items-center justify-between text-sm">
                      <span className="font-medium text-slate-100 truncate">
                        {t.name}
                        {t.is_finalist && (
                          <span className="ml-1.5 rounded bg-columbia-500/20 px-1.5 py-0.5 text-[10px] font-bold text-columbia-300">
                            FINALIST
                          </span>
                        )}
                      </span>
                      <span className="tabular-nums text-columbia-300 font-semibold ml-2">
                        {t.wins}-{t.losses}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Pool Play Games */}
      {bracket.pool_games.length > 0 && (
        <div>
          <h2 className="text-sm font-bold uppercase tracking-wider text-columbia-300 mb-3">
            Pool Play Results
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {bracket.pool_games.map((g) => (
              <button
                key={g.id}
                onClick={() => onSelectGame?.(g.id)}
                className="text-left flex items-center justify-between rounded-xl border border-mdnavy-700/80 bg-mdnavy-900/70 hover:border-columbia-400 px-4 py-3 text-sm transition-colors"
              >
                <div>
                  <div className="text-[11px] uppercase tracking-wider text-slate-400">
                    Game {g.game_number} · {g.round_label}
                  </div>
                  <div className="mt-0.5 font-semibold text-white">
                    <span className={g.home_score > g.away_score ? "text-columbia-300" : ""}>
                      {g.home_team} {g.home_score}
                    </span>
                    <span className="mx-2 text-slate-500">vs</span>
                    <span className={g.away_score > g.home_score ? "text-columbia-300" : ""}>
                      {g.away_team} {g.away_score}
                    </span>
                  </div>
                </div>
                <span className="text-xs font-semibold text-columbia-400">Stats →</span>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
