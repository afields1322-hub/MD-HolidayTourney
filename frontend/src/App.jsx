import React, { useEffect, useState } from "react";
import { fetchTournament } from "./api";
import Leaderboard from "./components/Leaderboard";
import BracketView from "./components/BracketView";
import AdminPanel from "./components/AdminPanel";
import PlayerModal from "./components/PlayerModal";
import GameModal from "./components/GameModal";

export default function App() {
  const [tab, setTab] = useState("leaderboard");
  const [tournament, setTournament] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);

  const [selectedPlayerId, setSelectedPlayerId] = useState(null);
  const [selectedGameId, setSelectedGameId] = useState(null);

  useEffect(() => {
    fetchTournament().then(setTournament).catch(console.error);
  }, [refreshKey]);

  function openPlayer(playerId) {
    setSelectedGameId(null);
    setSelectedPlayerId(playerId);
  }

  function openGame(gameId) {
    setSelectedPlayerId(null);
    setSelectedGameId(gameId);
  }

  return (
    <div className="min-h-screen bg-mdnavy-950 text-slate-100 pb-12">
      {/* Header — Mater Dei Navy & Columbia Blue */}
      <header className="sticky top-0 z-30 border-b border-columbia-500/30 bg-mdnavy-900/95 backdrop-blur">
        <div className="max-w-5xl mx-auto px-4 py-3.5 flex items-center justify-between gap-3">
          <div>
            <h1 className="text-base sm:text-lg font-extrabold tracking-tight text-white">
              Mater Dei Christmas Tournament
            </h1>
            <p className="text-xs text-columbia-300">
              {tournament ? `${tournament.year} Live TER & Bracket Tracker` : "Loading..."}
            </p>
          </div>
          {tournament?.championship_set && !tournament?.championship_final && (
            <span className="rounded-full bg-columbia-500/20 border border-columbia-400/50 px-2.5 py-1 text-[10px] font-bold uppercase text-columbia-300">
              Voting Mode
            </span>
          )}
        </div>

        {/* Nav Tabs */}
        <nav className="max-w-5xl mx-auto px-4 flex gap-5 text-xs sm:text-sm font-bold">
          {[
            { id: "leaderboard", label: "Leaderboard" },
            { id: "bracket", label: "Bracket & Pools" },
            { id: "admin", label: "Admin" },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => setTab(item.id)}
              className={`pb-2.5 border-b-2 transition-colors ${
                tab === item.id
                  ? "border-columbia-400 text-columbia-300"
                  : "border-transparent text-slate-400 hover:text-white"
              }`}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </header>

      <main className="max-w-5xl mx-auto px-3 sm:px-4 pt-4">
        {tab === "leaderboard" && (
          <Leaderboard
            teams={tournament?.standings || []}
            refreshKey={refreshKey}
            onSelectPlayer={openPlayer}
          />
        )}
        {tab === "bracket" && (
          <BracketView
            standings={tournament?.standings || []}
            refreshKey={refreshKey}
            onSelectGame={openGame}
          />
        )}
        {tab === "admin" && (
          <AdminPanel
            tournament={tournament}
            onPublished={() => setRefreshKey((k) => k + 1)}
          />
        )}
      </main>

      {/* Drill-down Modals */}
      <PlayerModal
        playerId={selectedPlayerId}
        onClose={() => setSelectedPlayerId(null)}
        onSelectGame={openGame}
      />
      <GameModal
        gameId={selectedGameId}
        onClose={() => setSelectedGameId(null)}
        onSelectPlayer={openPlayer}
      />
    </div>
  );
}
