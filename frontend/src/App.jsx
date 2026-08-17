import { useCallback, useEffect, useRef, useState } from "react";
import Board from "./Board.jsx";
import MoveHistory from "./MoveHistory.jsx";
import { createGame, getGame, getLegalMoves, playMove, socketUrl } from "./api.js";

// Liest die game-id aus der URL (?game=...), falls vorhanden.
function gameIdFromUrl() {
  return new URLSearchParams(window.location.search).get("game");
}

// Schreibt die game-id in die URL, ohne die Seite neu zu laden — so kann der
// Link kopiert und von einem zweiten Spieler geöffnet werden (Mensch vs.
// Mensch über zwei Clients).
function setGameIdInUrl(gameId) {
  const url = new URL(window.location.href);
  url.searchParams.set("game", gameId);
  window.history.replaceState({}, "", url);
}

const LABEL = { red: "Rot", black: "Schwarz" };

export default function App() {
  const [state, setState] = useState(null); // Spielzustand vom Backend
  const [selected, setSelected] = useState(null); // { row, col } | null
  const [targets, setTargets] = useState([]); // legale Zielfelder [[r,c], …]
  const [error, setError] = useState(null);
  const socketRef = useRef(null);

  // ----- Spiel laden oder anlegen (einmal beim Start) --------------------
  useEffect(() => {
    let cancelled = false;
    async function boot() {
      try {
        const existing = gameIdFromUrl();
        const data = existing ? await getGame(existing) : await createGame();
        if (cancelled) return;
        setGameIdInUrl(data.id);
        setState(data);
      } catch (err) {
        if (!cancelled) setError(`Konnte Spiel nicht laden: ${err.message}`);
      }
    }
    boot();
    return () => {
      cancelled = true;
    };
  }, []);

  // ----- WebSocket: Live-Updates, sobald wir eine game-id haben ----------
  const gameId = state?.id;
  useEffect(() => {
    if (!gameId) return;
    const ws = new WebSocket(socketUrl(gameId));
    socketRef.current = ws;
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.type === "state") {
        // Neuer Zustand (eigener Zug ODER Zug des Gegners) → Auswahl zurück.
        setState(msg.data);
        setSelected(null);
        setTargets([]);
      }
    };
    return () => ws.close();
  }, [gameId]);

  // ----- Klick auf ein Feld ---------------------------------------------
  const handleCellClick = useCallback(
    async (row, col) => {
      if (!state || state.is_over) return;
      setError(null);

      // 1) Ist ein Feld ausgewählt und (row,col) ein legales Ziel? → ziehen.
      const isTarget = targets.some(([r, c]) => r === row && c === col);
      if (selected && isTarget) {
        try {
          const data = await playMove(state.id, [selected.row, selected.col], [row, col]);
          // Fallback, falls das WS-Update mal ausbleibt: direkt setzen.
          setState(data);
          setSelected(null);
          setTargets([]);
        } catch (err) {
          setError(err.message);
        }
        return;
      }

      // 2) Eigene Figur (Farbe am Zug) angeklickt? → auswählen + Züge holen.
      const piece = state.board[row][col];
      if (piece && piece.color === state.side_to_move) {
        try {
          const info = await getLegalMoves(state.id, row, col);
          setSelected({ row, col });
          setTargets(info.targets);
        } catch (err) {
          setError(err.message);
        }
        return;
      }

      // 3) Sonst: Auswahl aufheben.
      setSelected(null);
      setTargets([]);
    },
    [state, selected, targets]
  );

  if (error && !state) {
    return <div className="app error-screen">{error}</div>;
  }
  if (!state) {
    return <div className="app">Lade Spiel…</div>;
  }

  const turnLabel = LABEL[state.side_to_move];
  let status;
  if (state.is_over) {
    status =
      state.result === "red_wins"
        ? "Rot gewinnt! 🏆"
        : "Schwarz gewinnt! 🏆";
  } else {
    status = `${turnLabel} am Zug` + (state.in_check ? " — Schach!" : "");
  }

  return (
    <div className="app">
      <header className="topbar">
        <h1>象棋 Xiangqi</h1>
        <div className="controls">
          <button onClick={() => window.location.assign(window.location.pathname)}>
            Neues Spiel
          </button>
          <button
            onClick={() => navigator.clipboard?.writeText(window.location.href)}
            title="Link kopieren, damit ein zweiter Spieler beitreten kann"
          >
            Link kopieren
          </button>
        </div>
      </header>

      <div className="layout">
        <div className="board-wrap">
          <div className={`status status-${state.side_to_move}`}>{status}</div>
          <Board
            board={state.board}
            selected={selected}
            targets={targets}
            lastMove={state.last_move}
            onCellClick={handleCellClick}
          />
          {error && <div className="error-banner">{error}</div>}
        </div>

        <aside className="sidebar">
          <MoveHistory history={state.history} />
          <div className="fen">
            <div className="fen-label">FEN</div>
            <code>{state.fen}</code>
          </div>
        </aside>
      </div>
    </div>
  );
}
