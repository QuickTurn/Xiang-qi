// Dünne Client-Schicht für die Backend-API.
//
// Die Basis-URL ist über die Umgebungsvariable VITE_API_URL konfigurierbar
// (Vite blendet nur mit VITE_ beginnende Variablen ins Frontend ein). Ohne
// Angabe wird das lokale Backend auf Port 8000 angenommen — passt für die
// lokale Entwicklung und den docker-compose-Standard.
const API_BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function asJson(response) {
  if (!response.ok) {
    // Der Server liefert Fehler als {"detail": "..."} — die Meldung
    // durchreichen, damit das UI z.B. "Illegaler Zug" anzeigen kann.
    let detail = response.statusText;
    try {
      detail = (await response.json()).detail ?? detail;
    } catch {
      /* kein JSON-Body */
    }
    throw new Error(detail);
  }
  return response.json();
}

export async function createGame() {
  return asJson(await fetch(`${API_BASE}/api/games`, { method: "POST" }));
}

export async function getGame(gameId) {
  return asJson(await fetch(`${API_BASE}/api/games/${gameId}`));
}

export async function getLegalMoves(gameId, row, col) {
  const url = `${API_BASE}/api/games/${gameId}/legal-moves?row=${row}&col=${col}`;
  return asJson(await fetch(url));
}

export async function playMove(gameId, from, to) {
  const response = await fetch(`${API_BASE}/api/games/${gameId}/moves`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ from, to }),
  });
  return asJson(response);
}

// WebSocket-URL aus der API-Basis ableiten: http→ws, https→wss.
export function socketUrl(gameId) {
  const wsBase = API_BASE.replace(/^http/, "ws");
  return `${wsBase}/ws/games/${gameId}`;
}
