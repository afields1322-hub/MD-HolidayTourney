import React, { useEffect, useState } from "react";
import { fetchGames, fetchTournament } from "./api";
import Leaderboard from "./components/Leaderboard";
import GamesAndPools from "./components/GamesAndPools";
import AdminPanel from "./components/AdminPanel";

export default function App() {
  const [tab, setTab] = useState("leaderboard");
  const [tournament, setTournament] = useState(null);
  const [games, setGames] = useState([]);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    fetchTournament().then(setTournament).catch(console.error);
    fetchGames().then(setGames).catch(console.error);
  }, [refreshKey]);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 pb-10">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-slate-800 bg-slate-950/90 backdrop-blur">
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between gap-3">
          <div>
            <h1 className="text-base sm:text-lg font-extrabold tracking-tight text-white">
              Mater Dei Christmas Tournament
            </h1>
            <p className="text-xs text-slate-400">
              {tournament ? `${tournament.year} Live TER & All-Tourney Tracker` : "Loading..."}
            </p>
          </div>
          {tournament?.championship_set && !tournament?.championship_final && (
            <span className="rounded-full bg-amber-500/20 border border-amber-500/40 px-2.5 py-1 text-[10px] font-bold uppercase text-amber-300">
              Voting Mode
            </span>
          )}
        </div>

        {/* Mobile Nav Tabs */}
        <nav className="max-w-5xl mx-auto px-4 flex gap-4 text-xs sm:text-sm font-semibold">
          {[
            { id: "leaderboard", label: "Leaderboard" },
            { id: "games", label: "Pools & Games" },
            { id: "admin", label: "Admin" },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => setTab(item.id)}
              className={`pb-2.5 border-b-2 transition-colors ${
                tab === item.id
                  ? "border-red-600 text-white"
                  : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </header>

      <main className="max-w-5xl mx-auto px-3 sm:px-4 pt-4">
        {tab === "leaderboard" && (
          <Leaderboard teams={tournament?.standings || []} refreshKey={refreshKey} />
        )}
        {tab === "games" && (
          <GamesAndPools standings={tournament?.standings || []} games={games} />
        )}
        {tab === "admin" && (
          <AdminPanel
            tournament={tournament}
            onPublished={() => setRefreshKey((k) => k + 1)}
          />
        )}
      </main>
    </div>
  );
}
