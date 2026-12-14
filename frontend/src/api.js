export async function fetchTournament() {
  const res = await fetch("/api/tournament");
  if (!res.ok) throw new Error("Failed to load tournament");
  return res.json();
}

export async function fetchLeaderboard({ sortBy = "ater", teamId = "", limit = 25 } = {}) {
  const params = new URLSearchParams({ sort_by: sortBy, limit: String(limit) });
  if (teamId) params.set("team_id", String(teamId));
  const res = await fetch(`/api/leaderboard?${params.toString()}`);
  if (!res.ok) throw new Error("Failed to load leaderboard");
  return res.json();
}

export async function fetchPlayerDetail(playerId) {
  const res = await fetch(`/api/players/${playerId}`);
  if (!res.ok) throw new Error("Failed to load player stats");
  return res.json();
}

export async function fetchGames() {
  const res = await fetch("/api/games");
  if (!res.ok) throw new Error("Failed to load games");
  return res.json();
}

export async function fetchGameDetail(gameId) {
  const res = await fetch(`/api/games/${gameId}`);
  if (!res.ok) throw new Error("Failed to load game box score");
  return res.json();
}

export async function fetchBracket() {
  const res = await fetch("/api/bracket");
  if (!res.ok) throw new Error("Failed to load bracket");
  return res.json();
}

export async function verifyAdminPin(pin) {
  const res = await fetch("/api/admin/verify-pin", {
    method: "POST",
    headers: { "X-Admin-Pin": pin },
  });
  return res.ok;
}

export async function uploadStatSheetOCR(pin, file) {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch("/api/admin/ocr", {
    method: "POST",
    headers: { "X-Admin-Pin": pin },
    body: form,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "OCR failed");
  }
  return res.json();
}

export async function validateGame(pin, payload) {
  const res = await fetch("/api/admin/games/validate", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Admin-Pin": pin },
    body: JSON.stringify(payload),
  });
  return res.json();
}

export async function publishGame(pin, payload) {
  const res = await fetch("/api/admin/games", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Admin-Pin": pin },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Publish failed");
  }
  return res.json();
}

export async function updateTournament(pin, patch) {
  const res = await fetch("/api/admin/tournament", {
    method: "PUT",
    headers: { "Content-Type": "application/json", "X-Admin-Pin": pin },
    body: JSON.stringify(patch),
  });
  if (!res.ok) throw new Error("Update failed");
  return res.json();
}
