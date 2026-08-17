"""
In-Memory-Verwaltung laufender Spiele.

**Design-Entscheidung (Phase 2):** Spiele leben nur im RAM, in einem einfachen
``dict[game_id -> Game]``. Für lokales Mensch-gegen-Mensch reicht das völlig; es
gibt (noch) keine DB, keinen extra Container, keine Persistenz über Neustarts.

Die Roadmap lässt die DB-Frage bewusst offen ("erst wenn der Bedarf klar ist").
Diese Klasse ist die einzige Stelle, an der Spiele gespeichert werden — ein
späterer Wechsel auf SQLite/Postgres tauscht nur diese Implementierung aus, die
API-Schicht (``main.py``) bleibt unverändert.
"""

from __future__ import annotations

import uuid

from xiangqi_engine import Game


class GameNotFound(KeyError):
    """Wird geworfen, wenn eine game_id nicht (mehr) existiert."""


class GameStore:
    def __init__(self) -> None:
        self._games: dict[str, Game] = {}

    def create(self) -> tuple[str, Game]:
        """Legt ein neues Spiel in der Grundstellung an, gibt (id, game) zurück."""
        game_id = uuid.uuid4().hex[:12]
        game = Game()
        self._games[game_id] = game
        return game_id, game

    def get(self, game_id: str) -> Game:
        try:
            return self._games[game_id]
        except KeyError as exc:
            raise GameNotFound(game_id) from exc

    def delete(self, game_id: str) -> None:
        self._games.pop(game_id, None)

    def __contains__(self, game_id: str) -> bool:
        return game_id in self._games

    def __len__(self) -> int:
        return len(self._games)
