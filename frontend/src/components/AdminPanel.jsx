import React, { useState } from "react";
import {
  publishGame,
  updateTournament,
  uploadStatSheetOCR,
  validateGame,
  verifyAdminPin,
} from "../api";

const STAT_FIELDS = ["fg2m", "fg2a", "fg3m", "fg3a", "ftm", "fta", "orb", "drb", "ast", "stl", "blk", "tov", "pts"];

export default function AdminPanel({ tournament, onPublished }) {
  const [pin, setPin] = useState("");
  const [unlocked, setUnlocked] = useState(false);
  const [pinErr, setPinErr] = useState("");

  const [uploading, setUploading] = useState(false);
  const [draft, setDraft] = useState(null);
  const [issues, setIssues] = useState([]);
  const [statusMsg, setStatusMsg] = useState("");

  async function handleUnlock(e) {
    e.preventDefault();
    setPinErr("");
    const ok = await verifyAdminPin(pin);
    if (ok) setUnlocked(true);
    else setPinErr("Incorrect PIN");
  }

  async function handleFileChange(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setStatusMsg("");
    try {
      const res = await uploadStatSheetOCR(pin, file);
      setDraft(res.game);
      setIssues(res.issues || []);
    } catch (err) {
      setStatusMsg(`OCR Error: ${err.message}`);
    } finally {
      setUploading(false);
    }
  }

  function updatePlayerStat(side, idx, field, val) {
    setDraft((prev) => {
      const next = structuredClone(prev);
      next[side].players[idx][field] =
        field === "last_name" || field === "first_name" || field === "jersey_no"
          ? val
          : Number(val) || 0;
      return next;
    });
  }

  async function handleRevalidate() {
    if (!draft) return;
    const res = await validateGame(pin, draft);
    setIssues(res.issues || []);
  }

  async function handlePublish() {
    if (!draft) return;
    setStatusMsg("");
    try {
      await publishGame(pin, draft);
      setDraft(null);
      setIssues([]);
      setStatusMsg("Game published and TER/aTER recalculated!");
      onPublished?.();
    } catch (err) {
      setStatusMsg(`Publish Error: ${err.message}`);
    }
  }

  async function toggleChampionshipSet() {
    await updateTournament(pin, { championship_set: !tournament.championship_set });
    onPublished?.();
  }

  if (!unlocked) {
    return (
      <form
        onSubmit={handleUnlock}
        className="max-w-xs mx-auto mt-6 space-y-3 rounded-xl border border-mdnavy-700 bg-mdnavy-900 p-5"
      >
        <h2 className="text-sm font-bold uppercase tracking-wider text-columbia-300">
          Stat Keeper Admin
        </h2>
        <input
          type="password"
          inputMode="numeric"
          placeholder="Enter Admin PIN"
          value={pin}
          onChange={(e) => setPin(e.target.value)}
          className="w-full rounded-lg bg-mdnavy-950 border border-mdnavy-700 px-3 py-2 text-sm text-white"
        />
        {pinErr && <p className="text-xs text-red-400">{pinErr}</p>}
        <button className="w-full rounded-lg bg-columbia-500 hover:bg-columbia-400 text-mdnavy-950 py-2 text-sm font-bold">
          Unlock
        </button>
      </form>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-mdnavy-700 bg-mdnavy-900/70 p-4">
        <label className="cursor-pointer rounded-lg bg-columbia-500 hover:bg-columbia-400 text-mdnavy-950 px-4 py-2 text-sm font-bold">
          {uploading ? "Scanning Stat Sheet..." : "Snap / Upload Stat Sheet"}
          <input
            type="file"
            accept="image/*,application/pdf"
            capture="environment"
            onChange={handleFileChange}
            className="hidden"
          />
        </label>

        <div className="flex flex-wrap gap-2">
          <button
            onClick={toggleChampionshipSet}
            className={`rounded-lg border px-3 py-2 text-xs font-semibold ${
              tournament?.championship_set
                ? "border-columbia-400 bg-columbia-500/20 text-columbia-300"
                : "border-mdnavy-700 bg-mdnavy-800 text-slate-300"
            }`}
          >
            {tournament?.championship_set
              ? "Championship Halftime Mode: ON"
              : "Enable Championship Halftime Mode"}
          </button>

          <a
            href="/api/admin/export.csv"
            onClick={(e) => {
              e.preventDefault();
              fetch("/api/admin/export.csv", { headers: { "X-Admin-Pin": pin } })
                .then((r) => r.blob())
                .then((blob) => {
                  const url = URL.createObjectURL(blob);
                  const a = document.createElement("a");
                  a.href = url;
                  a.download = `MDCT_${tournament?.year || 2026}_stats.csv`;
                  a.click();
                });
            }}
            className="rounded-lg border border-mdnavy-700 bg-mdnavy-800 px-3 py-2 text-xs font-semibold text-slate-200"
          >
            Export CSV
          </a>
        </div>
      </div>

      {statusMsg && (
        <div className="rounded-lg border border-columbia-500/40 bg-mdnavy-900 px-4 py-2.5 text-sm text-columbia-300">
          {statusMsg}
        </div>
      )}

      {draft && (
        <div className="space-y-4 rounded-xl border border-mdnavy-700 bg-mdnavy-900/80 p-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-bold uppercase tracking-wider text-columbia-300">
              Review Extracted Box Score
            </h3>
            <div className="flex gap-2">
              <button
                onClick={handleRevalidate}
                className="rounded-lg border border-mdnavy-700 px-3 py-1.5 text-xs font-semibold"
              >
                Re-check Math
              </button>
              <button
                onClick={handlePublish}
                className="rounded-lg bg-emerald-600 hover:bg-emerald-500 px-4 py-1.5 text-xs font-bold text-white"
              >
                Publish Game
              </button>
            </div>
          </div>

          {issues.length > 0 && (
            <div className="rounded-lg border border-red-800 bg-red-950/60 p-3 space-y-1">
              <div className="text-xs font-bold text-red-300 uppercase">Math / OCR Checks</div>
              {issues.map((iss, i) => (
                <div key={i} className="text-xs text-red-200">
                  • [{iss.severity.toUpperCase()}] {iss.message}
                </div>
              ))}
            </div>
          )}

          {["home", "away"].map((side) => (
            <div key={side} className="space-y-2">
              <div className="text-sm font-bold text-slate-200">
                {side.toUpperCase()}: {draft[side].team_name} ({draft[side].score})
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-xs border-collapse">
                  <thead>
                    <tr className="text-slate-400 border-b border-mdnavy-800">
                      <th className="p-1 text-left">#</th>
                      <th className="p-1 text-left">Last</th>
                      {STAT_FIELDS.map((f) => (
                        <th key={f} className="p-1 text-right uppercase">{f}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {draft[side].players.map((p, idx) => (
                      <tr key={idx} className="border-b border-mdnavy-800/60">
                        <td className="p-1">
                          <input
                            value={p.jersey_no}
                            onChange={(e) => updatePlayerStat(side, idx, "jersey_no", e.target.value)}
                            className="w-9 rounded bg-mdnavy-950 border border-mdnavy-800 px-1 py-0.5"
                          />
                        </td>
                        <td className="p-1">
                          <input
                            value={p.last_name}
                            onChange={(e) => updatePlayerStat(side, idx, "last_name", e.target.value)}
                            className="w-24 rounded bg-mdnavy-950 border border-mdnavy-800 px-1 py-0.5"
                          />
                        </td>
                        {STAT_FIELDS.map((f) => (
                          <td key={f} className="p-1 text-right">
                            <input
                              type="number"
                              value={p[f]}
                              onChange={(e) => updatePlayerStat(side, idx, f, e.target.value)}
                              className="w-11 text-right rounded bg-mdnavy-950 border border-mdnavy-800 px-1 py-0.5 tabular-nums"
                            />
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
