"""
FastAPI-App: REST-Endpunkte + WebSocket für Xiangqi.

Architektur (bewusst dünn gehalten):
  - Die Spiellogik kommt komplett aus der Phase-1-Engine (``xiangqi_engine``).
  - ``store.py`` hält die laufenden Spiele (In-Memory).
  - ``state.py`` übersetzt Engine-Zustand → JSON.
  - ``connections.py`` verteilt Live-Updates über WebSockets.
Diese Datei verdrahtet nur HTTP/WS mit diesen Bausteinen und enthält selbst
keine Spielregeln.

Start (lokal, aus ``backend/``):  uvicorn app.main:app --reload
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Response, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from xiangqi_engine import str_to_move

from .connections import ConnectionManager
from .schemas import MoveRequest
from .state import game_to_json, legal_targets_json
from .store import GameNotFound, GameStore

app = FastAPI(title="Xiangqi API", version="0.2.0")

# CORS: Das React-Frontend läuft auf einem anderen Port (z.B. 5173) als das
# Backend (8000). Ohne diese Freigabe würde der Browser die Anfragen blocken.
# Für lokale Entwicklung großzügig; in Phase 5 (Deployment) wird das eingegrenzt.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = GameStore()
manager = ConnectionManager()


def _get_game_or_404(game_id: str):
    try:
        return store.get(game_id)
    except GameNotFound:
        raise HTTPException(status_code=404, detail=f"Spiel {game_id} nicht gefunden")


def _parse_move(game_id: str, req: MoveRequest):
    """Baut aus dem Request einen Engine-Move ``((r1,c1),(r2,c2))``."""
    if req.uci is not None:
        try:
            return str_to_move(req.uci)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
    if req.from_ is not None and req.to is not None:
        return ((req.from_[0], req.from_[1]), (req.to[0], req.to[1]))
    raise HTTPException(
        status_code=422,
        detail="Zug braucht entweder 'from'+'to' oder 'uci'.",
    )


# --------------------------------------------------------------------------
# REST
# --------------------------------------------------------------------------

@app.get("/api/health")
def health() -> dict:
    """Einfacher Health-Check (praktisch für docker-compose / Deployment)."""
    return {"status": "ok", "games": len(store)}


@app.post("/api/games", status_code=201)
def create_game() -> dict:
    """Legt ein neues Spiel in der Grundstellung an."""
    game_id, game = store.create()
    return game_to_json(game_id, game)


@app.get("/api/games/{game_id}")
def get_game(game_id: str) -> dict:
    """Aktueller Zustand eines Spiels."""
    game = _get_game_or_404(game_id)
    return game_to_json(game_id, game)


@app.get("/api/games/{game_id}/legal-moves")
def legal_moves(game_id: str, row: int, col: int) -> dict:
    """
    Legale Zielfelder der Figur auf (row, col). Das Frontend ruft das beim
    Anklicken einer Figur ab, um die möglichen Züge zu highlighten.
    """
    game = _get_game_or_404(game_id)
    return legal_targets_json(game, row, col)


@app.post("/api/games/{game_id}/moves")
async def play_move(game_id: str, req: MoveRequest) -> dict:
    """
    Führt einen Zug aus und schickt den neuen Zustand an alle verbundenen
    Clients (WebSocket-Broadcast). Ein illegaler Zug ergibt 409 Conflict.
    """
    game = _get_game_or_404(game_id)
    move = _parse_move(game_id, req)

    try:
        game.play(move)  # validiert selbst und wirft ValueError bei illegal
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    state = game_to_json(game_id, game)
    # Alle Zuschauer/Mitspieler bekommen den neuen Stand gepusht.
    await manager.broadcast(game_id, {"type": "state", "data": state})
    return state


@app.delete("/api/games/{game_id}", status_code=204, response_class=Response)
def delete_game(game_id: str) -> Response:
    _get_game_or_404(game_id)
    store.delete(game_id)
    # 204 = No Content: leerer Body, deshalb explizit eine leere Response statt
    # eines dicts (sonst würde FastAPI JSON erzeugen wollen).
    return Response(status_code=204)


# --------------------------------------------------------------------------
# WebSocket
# --------------------------------------------------------------------------

@app.websocket("/ws/games/{game_id}")
async def game_socket(websocket: WebSocket, game_id: str) -> None:
    """
    Live-Verbindung zu einem Spiel. Beim Verbinden wird sofort der aktuelle
    Zustand geschickt; danach kommt bei jedem Zug (egal von welchem Client) ein
    Update. Züge selbst laufen weiterhin über den REST-Endpunkt — der Socket ist
    reiner Push-Kanal, das hält die Logik an einer Stelle.
    """
    try:
        game = store.get(game_id)
    except GameNotFound:
        # 1008 = "policy violation"; hier: Spiel existiert nicht.
        await websocket.close(code=1008)
        return

    await manager.connect(game_id, websocket)
    try:
        await websocket.send_json({"type": "state", "data": game_to_json(game_id, game)})
        # Wir erwarten keine Nachrichten vom Client, halten die Verbindung aber
        # offen und lauschen, um ein sauberes Disconnect zu erkennen.
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(game_id, websocket)
