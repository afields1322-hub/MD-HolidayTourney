import React, { useEffect, useState } from "react";
import { fetchGameDetail } from "../api";

function TeamBoxTable({ team, onSelectPlayer }) {
  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-bold text-columbia-300">{team.team_name}</h3>
        <span className="text-xs text-slate-400">
          FG {team.fg2m + team.fg3m}-{team.fg2a + team.fg3a} · 3PT {team.fg3m}-{team.fg3a} · FT {team.ftm}-{team.fta}
        </span>
      </div>

      <div className="overflow-x-auto rounded-xl border border-mdnavy-700/80">
        <table className="w-full text-xs text-left border-collapse">
          <thead>
            <tr className="bg-mdnavy-950 text-slate-400 uppercase text-[10px]">
              <th className="px-2.5 py-2">Player</th>
              <th className="px-2 py-2 text-right">PTS</th>
              <th className="px-2 py-2 text-right">FG</th>
              <th className="px-2 py-2 text-right">3PT</th>
              <th className="px-2 py-2 text-right">FT</th>
              <th className="px-2 py-2 text-right">TRB</th>
              <th className="px-2 py-2 text-right">AST</th>
              <th className="px-2 py-2 text-right">STL</th>
              <th className="px-2 py-2 text-right">BLK</th>
              <th className="px-2 py-2 text-right">TOV</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-mdnavy-800">
            {team.players.map((p) => (
              <tr
                key={p.player_id}
                onClick={() => onSelectPlayer?.(p.player_id)}
                className="hover:bg-mdnavy-800/70 cursor-pointer"
              >
                <td className="px-2.5 py-2 font-semibold text-columbia-300 whitespace-nowrap">
                  {p.jersey_no ? `#${p.jersey_no} ` : ""}
                  {p.display_name}
                </td>
                <td className="px-2 py-2 text-right font-bold text-white tabular-nums">{p.pts}</td>
                <td className="px-2 py-2 text-right tabular-nums text-slate-300">
                  {p.fg2m + p.fg3m}-{p.fg2a + p.fg3a}
                </td>
                <td className="px-2 py-2 text-right tabular-nums text-slate-300">
                  {p.fg3m}-{p.fg3a}
                </td>
                <td className="px-2 py-2 text-right tabular-nums text-slate-300">
                  {p.ftm}-{p.fta}
                </td>
                <td className="px-2 py-2 text-right tabular-nums">{p.trb}</td>
                <td className="px-2 py-2 text-right tabular-nums">{p.ast}</td>
                <td className="px-2 py-2 text-right tabular-nums">{p.stl}</td>
                <td className="px-2 py-2 text-right tabular-nums">{p.blk}</td>
                <td className="px-2 py-2 text-right tabular-nums">{p.tov}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function GameModal({ gameId, onClose, onSelectPlayer }) {
  const [game, setGame] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!gameId) return;
    setLoading(true);
    fetchGameDetail(gameId)
      .then(setGame)
      .finally(() => setLoading(false));
  }, [gameId]);

  if (!gameId) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-end sm:items-center justify-center bg-black/75 backdrop-blur-sm p-0 sm:p-4"
      onClick={onClose}
    >
      <div
        className="w-full sm:max-w-3xl max-h-[90vh] overflow-y-auto rounded-t-2xl sm:rounded-2xl border border-columbia-500/40 bg-mdnavy-900 text-slate-100 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {loading || !game ? (
          <div className="p-8 text-center text-sm text-slate-300">Loading box score...</div>
        ) : (
          <div className="p-5 space-y-5">
            {/* Scoreboard Header */}
            <div className="flex items-start justify-between gap-3 border-b border-mdnavy-700 pb-4">
              <div>
                <div className="text-[11px] font-bold uppercase tracking-wider text-columbia-400">
                  Game {game.game_number} · {game.round_label}
                </div>
                <div className="mt-1 flex items-baseline gap-3 text-lg sm:text-xl font-extrabold text-white">
                  <span className={game.home.score > game.away.score ? "text-columbia-300" : ""}>
                    {game.home.team_name} {game.home.score}
                  </span>
                  <span className="text-slate-500 text-sm">vs</span>
                  <span className={game.away.score > game.home.score ? "text-columbia-300" : ""}>
                    {game.away.team_name} {game.away.score}
                  </span>
                </div>
              </div>
              <button
                onClick={onClose}
                className="rounded-lg bg-mdnavy-800 hover:bg-mdnavy-700 px-3 py-1.5 text-xs font-bold text-slate-200"
              >
                Close
              </button>
            </div>

            <TeamBoxTable team={game.home} onSelectPlayer={onSelectPlayer} />
            <TeamBoxTable team={game.away} onSelectPlayer={onSelectPlayer} />
          </div>
        )}
      </div>
    </div>
  );
}
