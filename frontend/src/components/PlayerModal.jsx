import React, { useEffect, useState } from "react";
import { fetchPlayerDetail } from "../api";

export default function PlayerModal({ playerId, onClose, onSelectGame }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!playerId) return;
    setLoading(true);
    fetchPlayerDetail(playerId)
      .then(setData)
      .finally(() => setLoading(false));
  }, [playerId]);

  if (!playerId) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-end sm:items-center justify-center bg-black/75 backdrop-blur-sm p-0 sm:p-4"
      onClick={onClose}
    >
      <div
        className="w-full sm:max-w-2xl max-h-[90vh] overflow-y-auto rounded-t-2xl sm:rounded-2xl border border-columbia-500/40 bg-mdnavy-900 text-slate-100 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {loading || !data ? (
          <div className="p-8 text-center text-sm text-slate-300">Loading player profile...</div>
        ) : (
          <div className="p-5 space-y-5">
            {/* Header */}
            <div className="flex items-start justify-between gap-3 border-b border-mdnavy-700 pb-4">
              <div>
                <div className="flex items-center gap-2">
                  {data.jersey_no && (
                    <span className="rounded bg-columbia-500/20 border border-columbia-400/40 px-2 py-0.5 text-xs font-bold text-columbia-300">
                      #{data.jersey_no}
                    </span>
                  )}
                  <h2 className="text-xl font-extrabold text-white">{data.display_name}</h2>
                </div>
                <p className="text-xs text-columbia-300 mt-1">
                  {data.team_name} ({data.team_record}) · {data.games_played} GP
                </p>
              </div>
              <button
                onClick={onClose}
                className="rounded-lg bg-mdnavy-800 hover:bg-mdnavy-700 px-3 py-1.5 text-xs font-bold text-slate-200"
              >
                Close
              </button>
            </div>

            {/* Key Metrics */}
            <div className="grid grid-cols-4 gap-2 text-center">
              {[
                { label: "aTER", value: data.ater.toFixed(2), accent: true },
                { label: "TER", value: data.ter.toFixed(2) },
                { label: "PPG", value: data.ppg.toFixed(1) },
                { label: "RPG", value: data.rpg.toFixed(1) },
              ].map((m) => (
                <div
                  key={m.label}
                  className={`rounded-xl border p-2.5 ${
                    m.accent
                      ? "border-columbia-400 bg-columbia-500/15"
                      : "border-mdnavy-700 bg-mdnavy-950/60"
                  }`}
                >
                  <div className="text-[10px] font-bold uppercase tracking-wider text-columbia-300">
                    {m.label}
                  </div>
                  <div className="text-lg font-extrabold text-white tabular-nums mt-0.5">
                    {m.value}
                  </div>
                </div>
              ))}
            </div>

            {/* Shooting Splits & Totals */}
            <div className="grid grid-cols-3 gap-2 text-center text-xs">
              <div className="rounded-lg bg-mdnavy-950/60 border border-mdnavy-800 p-2.5">
                <div className="text-slate-400 uppercase text-[10px]">FG%</div>
                <div className="font-bold text-white text-sm mt-0.5">{data.fg_pct}%</div>
                <div className="text-slate-400 text-[10px]">
                  {data.fg2m + data.fg3m}-{data.fg2a + data.fg3a}
                </div>
              </div>
              <div className="rounded-lg bg-mdnavy-950/60 border border-mdnavy-800 p-2.5">
                <div className="text-slate-400 uppercase text-[10px]">3P%</div>
                <div className="font-bold text-white text-sm mt-0.5">{data.fg3_pct}%</div>
                <div className="text-slate-400 text-[10px]">
                  {data.fg3m}-{data.fg3a}
                </div>
              </div>
              <div className="rounded-lg bg-mdnavy-950/60 border border-mdnavy-800 p-2.5">
                <div className="text-slate-400 uppercase text-[10px]">FT%</div>
                <div className="font-bold text-white text-sm mt-0.5">{data.ft_pct}%</div>
                <div className="text-slate-400 text-[10px]">
                  {data.ftm}-{data.fta}
                </div>
              </div>
            </div>

            {/* Totals Strip */}
            <div className="flex flex-wrap justify-between gap-2 rounded-lg bg-mdnavy-950/60 border border-mdnavy-800 px-3 py-2 text-xs">
              <span><strong>PTS:</strong> {data.pts}</span>
              <span><strong>TRB:</strong> {data.trb} ({data.orb}O/{data.drb}D)</span>
              <span><strong>AST:</strong> {data.ast}</span>
              <span><strong>STL:</strong> {data.stl}</span>
              <span><strong>BLK:</strong> {data.blk}</span>
              <span><strong>TOV:</strong> {data.tov}</span>
            </div>

            {/* Game Log */}
            <div>
              <h3 className="text-xs font-bold uppercase tracking-wider text-columbia-300 mb-2">
                Game-by-Game Log
              </h3>
              <div className="overflow-x-auto rounded-xl border border-mdnavy-700/80">
                <table className="w-full text-xs text-left border-collapse">
                  <thead>
                    <tr className="bg-mdnavy-950 text-slate-400 uppercase text-[10px]">
                      <th className="px-2.5 py-2">Opp</th>
                      <th className="px-2 py-2">Res</th>
                      <th className="px-2 py-2 text-right">PTS</th>
                      <th className="px-2 py-2 text-right">TRB</th>
                      <th className="px-2 py-2 text-right">AST</th>
                      <th className="px-2 py-2 text-right">STL</th>
                      <th className="px-2 py-2 text-right">BLK</th>
                      <th className="px-2 py-2 text-right">TOV</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-mdnavy-800">
                    {data.game_log.map((g) => (
                      <tr
                        key={g.game_id}
                        onClick={() => onSelectGame?.(g.game_id)}
                        className="hover:bg-mdnavy-800/70 cursor-pointer"
                      >
                        <td className="px-2.5 py-2 font-semibold text-columbia-300 whitespace-nowrap">
                          vs {g.opponent}
                        </td>
                        <td className="px-2 py-2 text-slate-300 whitespace-nowrap">{g.result}</td>
                        <td className="px-2 py-2 text-right font-bold text-white tabular-nums">{g.pts}</td>
                        <td className="px-2 py-2 text-right tabular-nums">{g.trb}</td>
                        <td className="px-2 py-2 text-right tabular-nums">{g.ast}</td>
                        <td className="px-2 py-2 text-right tabular-nums">{g.stl}</td>
                        <td className="px-2 py-2 text-right tabular-nums">{g.blk}</td>
                        <td className="px-2 py-2 text-right tabular-nums">{g.tov}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
