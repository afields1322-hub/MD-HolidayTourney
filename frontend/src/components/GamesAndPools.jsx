import React from "react";

export default function GamesAndPools({ standings = [], games = [] }) {
  const pools = ["A", "B", "C", "D"];

  return (
    <div className="space-y-6">
      {/* Pool Standings */}
      <div>
        <h2 className="text-sm font-bold uppercase tracking-wider text-slate-400 mb-3">
          Pool Standings
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {pools.map((pool) => {
            const poolTeams = standings
              .filter((t) => t.pool === pool)
              .sort((a, b) => b.wins - a.wins || (a.place ?? 99) - (b.place ?? 99));
            return (
              <div key={pool} className="rounded-xl border border-slate-800 bg-slate-900/70 p-3">
                <div className="text-xs font-bold uppercase tracking-wider text-red-400 mb-2">
                  Pool {pool}
                </div>
                <div className="space-y-1.5">
                  {poolTeams.map((t) => (
                    <div key={t.team_id} className="flex items-center justify-between text-sm">
                      <span className="font-medium text-slate-100">
                        {t.name}
                        {t.is_finalist && (
                          <span className="ml-1.5 rounded bg-amber-500/20 px-1.5 py-0.5 text-[10px] font-bold text-amber-300">
                            FINALIST
                          </span>
                        )}
                      </span>
                      <span className="tabular-nums text-slate-300 font-semibold">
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

      {/* Game Results */}
      <div>
        <h2 className="text-sm font-bold uppercase tracking-wider text-slate-400 mb-3">
          Game Results
        </h2>
        {games.length === 0 ? (
          <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 text-center text-sm text-slate-400">
            No games logged yet.
          </div>
        ) : (
          <div className="space-y-2">
            {games.map((g) => (
              <div
                key={g.id}
                className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-900/70 px-4 py-3 text-sm"
              >
                <div>
                  <div className="text-[11px] uppercase tracking-wider text-slate-400">
                    Game {g.game_number} · {g.round_label}
                  </div>
                  <div className="mt-0.5 font-semibold text-slate-100">
                    <span className={g.home_score > g.away_score ? "text-amber-300" : ""}>
                      {g.home_team} {g.home_score}
                    </span>
                    <span className="mx-2 text-slate-500">vs</span>
                    <span className={g.away_score > g.home_score ? "text-amber-300" : ""}>
                      {g.away_team} {g.away_score}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
