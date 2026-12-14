import React, { useEffect, useState } from "react";
import { fetchLeaderboard } from "../api";

const COLUMNS = [
  { key: "ater", label: "aTER", fmt: (v) => v.toFixed(2) },
  { key: "ter", label: "TER", fmt: (v) => v.toFixed(2) },
  { key: "pts", label: "PTS" },
  { key: "trb", label: "TRB" },
  { key: "ast", label: "AST" },
  { key: "stl", label: "STL" },
  { key: "blk", label: "BLK" },
  { key: "tov", label: "TOV" },
];

export default function Leaderboard({ teams = [], refreshKey, onSelectPlayer }) {
  const [sortBy, setSortBy] = useState("ater");
  const [teamId, setTeamId] = useState("");
  const [limit, setLimit] = useState(25);
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    fetchLeaderboard({ sortBy, teamId, limit })
      .then(setRows)
      .finally(() => setLoading(false));
  }, [sortBy, teamId, limit, refreshKey]);

  return (
    <div className="space-y-3">
      {/* Filter Bar */}
      <div className="flex flex-wrap items-center gap-2">
        <select
          value={teamId}
          onChange={(e) => setTeamId(e.target.value)}
          className="flex-1 min-w-[160px] rounded-lg bg-mdnavy-900 border border-mdnavy-700 px-3 py-2 text-sm text-white focus:border-columbia-400 focus:outline-none"
        >
          <option value="">All Schools (Top {limit})</option>
          {teams.map((t) => (
            <option key={t.team_id} value={t.team_id}>
              {t.name} ({t.wins}-{t.losses})
            </option>
          ))}
        </select>

        {!teamId && (
          <div className="flex rounded-lg bg-mdnavy-900 border border-mdnavy-700 p-0.5 text-xs">
            {[20, 25].map((n) => (
              <button
                key={n}
                onClick={() => setLimit(n)}
                className={`px-2.5 py-1.5 rounded-md font-semibold transition-colors ${
                  limit === n
                    ? "bg-columbia-500 text-mdnavy-950"
                    : "text-slate-300 hover:text-white"
                }`}
              >
                Top {n}
              </button>
            ))}
          </div>
        )}
      </div>

      <p className="text-[11px] text-columbia-300/80">
        Tap any player to view full shooting splits &amp; game-by-game log.
      </p>

      {/* Mobile-friendly scrollable table with sticky Rank + Player */}
      <div className="overflow-x-auto rounded-xl border border-mdnavy-700/80 bg-mdnavy-900/70">
        <table className="w-full text-left border-collapse text-xs sm:text-sm">
          <thead>
            <tr className="border-b border-mdnavy-700 bg-mdnavy-900 text-columbia-300/80 uppercase text-[11px] tracking-wider">
              <th className="sticky left-0 z-20 bg-mdnavy-900 px-2.5 py-3 w-8 text-center">#</th>
              <th className="sticky left-8 z-20 bg-mdnavy-900 px-2.5 py-3 min-w-[130px] shadow-[2px_0_4px_rgba(0,0,0,0.35)]">
                Player
              </th>
              <th className="px-2.5 py-3 min-w-[95px]">School</th>
              {COLUMNS.map((col) => (
                <th
                  key={col.key}
                  onClick={() => setSortBy(col.key)}
                  className={`px-2.5 py-3 text-right cursor-pointer select-none whitespace-nowrap ${
                    sortBy === col.key ? "text-columbia-300 font-bold" : "hover:text-white"
                  }`}
                >
                  {col.label}
                  {sortBy === col.key ? " ↓" : ""}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-mdnavy-800/80">
            {loading ? (
              <tr>
                <td colSpan={11} className="py-8 text-center text-slate-400">
                  Loading stats...
                </td>
              </tr>
            ) : rows.length === 0 ? (
              <tr>
                <td colSpan={11} className="py-8 text-center text-slate-400">
                  No player stats recorded yet.
                </td>
              </tr>
            ) : (
              rows.map((r) => (
                <tr
                  key={r.player_id}
                  onClick={() => onSelectPlayer?.(r.player_id)}
                  className="hover:bg-mdnavy-800/70 cursor-pointer transition-colors"
                >
                  <td className="sticky left-0 z-10 bg-mdnavy-950/95 px-2.5 py-2.5 text-center font-semibold text-slate-400">
                    {r.rank}
                  </td>
                  <td className="sticky left-8 z-10 bg-mdnavy-950/95 px-2.5 py-2.5 font-semibold text-columbia-300 hover:underline whitespace-nowrap shadow-[2px_0_4px_rgba(0,0,0,0.35)]">
                    {r.display_name}
                  </td>
                  <td className="px-2.5 py-2.5 text-slate-300 whitespace-nowrap">
                    {r.team_name}
                  </td>
                  {COLUMNS.map((col) => (
                    <td
                      key={col.key}
                      className={`px-2.5 py-2.5 text-right tabular-nums ${
                        sortBy === col.key
                          ? "font-bold text-columbia-300 bg-columbia-500/10"
                          : "text-slate-100"
                      }`}
                    >
                      {col.fmt ? col.fmt(r[col.key]) : r[col.key]}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
