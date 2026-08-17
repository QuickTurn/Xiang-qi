"""
Verwaltung der WebSocket-Verbindungen pro Spiel.

Ein **WebSocket** ist eine dauerhaft offene, bidirektionale Verbindung zwischen
Browser und Server. Anders als bei REST (Frage → Antwort → Verbindung zu) bleibt
sie bestehen, sodass der Server von sich aus Nachrichten schicken kann. Genau das
brauchen wir hier: Zieht Spieler A einen Zug, soll Spieler B den neuen Brettstand
sofort sehen, ohne den Server aktiv zu fragen ("pushen" statt "pollen").

Der ``ConnectionManager`` merkt sich, welche Sockets zu welchem Spiel gehören,
und kann an alle Teilnehmer eines Spiels gleichzeitig senden (Broadcast).
"""

from __future__ import annotations

from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        # Pro Spiel eine Menge offener Sockets. defaultdict spart das manuelle
        # Anlegen der Menge beim ersten Verbinden.
        self._rooms: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, game_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms[game_id].add(websocket)

    def disconnect(self, game_id: str, websocket: WebSocket) -> None:
        room = self._rooms.get(game_id)
        if room is None:
            return
        room.discard(websocket)
        if not room:  # leeren Raum aufräumen
            self._rooms.pop(game_id, None)

    async def broadcast(self, game_id: str, message: dict) -> None:
        """Schickt ``message`` (als JSON) an alle Sockets dieses Spiels."""
        room = self._rooms.get(game_id)
        if not room:
            return
        # Über eine Kopie iterieren: ein Senden kann fehlschlagen und den Socket
        # entfernen, das würde sonst die laufende Iteration sprengen.
        dead: list[WebSocket] = []
        for socket in list(room):
            try:
                await socket.send_json(message)
            except Exception:
                dead.append(socket)
        for socket in dead:
            self.disconnect(game_id, socket)
