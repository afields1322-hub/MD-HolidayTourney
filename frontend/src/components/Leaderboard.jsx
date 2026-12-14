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

export default function Leaderboard({ teams = [], refreshKey }) {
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
          className="flex-1 min-w-[160px] rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-sm text-slate-100"
        >
          <option value="">All Schools (Top {limit})</option>
          {teams.map((t) => (
            <option key={t.team_id} value={t.team_id}>
              {t.name} ({t.wins}-{t.losses})
            </option>
          ))}
        </select>

        {!teamId && (
          <div className="flex rounded-lg bg-slate-900 border border-slate-700 p-0.5 text-xs">
            {[20, 25].map((n) => (
              <button
                key={n}
                onClick={() => setLimit(n)}
                className={`px-2.5 py-1.5 rounded-md font-semibold ${
                  limit === n ? "bg-red-700 text-white" : "text-slate-400"
                }`}
              >
                Top {n}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Mobile-friendly scrollable table with sticky Rank + Player */}
      <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/70">
        <table className="w-full text-left border-collapse text-xs sm:text-sm">
          <thead>
            <tr className="border-b border-slate-800 bg-slate-900 text-slate-400 uppercase text-[11px] tracking-wider">
              <th className="sticky left-0 z-20 bg-slate-900 px-2.5 py-3 w-8 text-center">#</th>
              <th className="sticky left-8 z-20 bg-slate-900 px-2.5 py-3 min-w-[125px] shadow-[2px_0_4px_rgba(0,0,0,0.3)]">
                Player
              </th>
              <th className="px-2.5 py-3 min-w-[95px]">School</th>
              {COLUMNS.map((col) => (
                <th
                  key={col.key}
                  onClick={() => setSortBy(col.key)}
                  className={`px-2.5 py-3 text-right cursor-pointer select-none whitespace-nowrap ${
                    sortBy === col.key ? "text-amber-400 font-bold" : "hover:text-slate-200"
                  }`}
                >
                  {col.label}
                  {sortBy === col.key ? " ↓" : ""}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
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
                <tr key={r.player_id} className="hover:bg-slate-800/40">
                  <td className="sticky left-0 z-10 bg-slate-950/95 px-2.5 py-2.5 text-center font-semibold text-slate-400">
                    {r.rank}
                  </td>
                  <td className="sticky left-8 z-10 bg-slate-950/95 px-2.5 py-2.5 font-semibold text-slate-100 whitespace-nowrap shadow-[2px_0_4px_rgba(0,0,0,0.3)]">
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
                          ? "font-bold text-amber-300 bg-amber-500/5"
                          : "text-slate-200"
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
