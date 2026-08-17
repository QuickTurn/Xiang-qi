"""
Übersetzt den Engine-Zustand (``Game``) in einfache JSON-taugliche dicts, wie
das Frontend sie zum Rendern braucht.

Die Engine kennt bewusst nichts von HTTP oder JSON (siehe Phase 1: ``rules.py``
ist zustandslos, ``Game`` nur die dünne Klammer). Diese Schicht ist die einzige
Stelle, an der Engine-Typen (``Piece``, ``Color``, ``Move`` …) auf ein
Transport-Format abgebildet werden — so bleibt die Engine unabhängig und das
API-Format an *einem* Ort definiert.
"""

from __future__ import annotations

from xiangqi_engine import (
    Board,
    Color,
    Game,
    Move,
    Result,
    legal_moves_from,
    move_to_str,
)

# Result-Enum → String fürs Frontend. Eine explizite Tabelle statt ``.value``,
# damit das API-Format nicht versehentlich an interne Enum-Namen gekoppelt ist.
_RESULT_TO_STR = {
    Result.ONGOING: "ongoing",
    Result.RED_WINS: "red_wins",
    Result.BLACK_WINS: "black_wins",
}


def color_to_str(color: Color) -> str:
    return "red" if color == Color.RED else "black"


def _square_to_json(row: int, col: int, board: Board) -> dict | None:
    """Ein einzelnes Feld: entweder ``None`` (leer) oder {type, color}."""
    piece = board.piece_at(row, col)
    if piece is None:
        return None
    return {"type": piece.type.value, "color": color_to_str(piece.color)}


def board_to_json(board: Board) -> list[list[dict | None]]:
    """
    Das Brett als 10×9-Matrix, Reihe 0 oben (Schwarz), Reihe 9 unten (Rot) —
    exakt so, wie die Engine intern indiziert. Das Frontend rendert Reihe 0
    oben und muss deshalb nichts spiegeln.
    """
    return [
        [_square_to_json(row, col, board) for col in range(Board.COLS)]
        for row in range(Board.ROWS)
    ]


def _move_to_json(move: Move) -> dict:
    (r1, c1), (r2, c2) = move
    return {"from": [r1, c1], "to": [r2, c2], "uci": move_to_str(move)}


def game_to_json(game_id: str, game: Game) -> dict:
    """Der komplette, für das Frontend relevante Spielzustand."""
    history = game.history
    return {
        "id": game_id,
        "fen": game.to_fen(),
        "board": board_to_json(game.board),
        "side_to_move": color_to_str(game.side_to_move),
        "in_check": game.is_check(),
        "result": _RESULT_TO_STR[game.result()],
        "is_over": game.is_over(),
        "fullmove_number": game.fullmove_number,
        "history": [move_to_str(m) for m in history],
        "last_move": _move_to_json(history[-1]) if history else None,
    }


def legal_targets_json(game: Game, row: int, col: int) -> dict:
    """
    Die legalen Zielfelder einer Figur — genau das, was das Frontend zum
    Highlighten braucht. Baut direkt auf ``legal_moves_from`` aus Phase 1 auf.
    """
    moves = legal_moves_from(game.board, row, col)
    return {
        "from": [row, col],
        "targets": [[m[1][0], m[1][1]] for m in moves],
        "moves": [move_to_str(m) for m in moves],
    }
