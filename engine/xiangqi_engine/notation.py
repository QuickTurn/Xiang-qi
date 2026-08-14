from __future__ import annotations

from .board import Board, Color, Piece, PieceType
from .moves import Move

# --------------------------------------------------------------------------
# FEN für Xiangqi
#
# Aufbau (durch Leerzeichen getrennt):
#   <Stellung> <am Zug> <->  <->  <Halbzüge> <Zugnummer>
#
# Die Stellung wird von Reihe 0 (oben, Schwarz) bis Reihe 9 (unten, Rot)
# gelesen, Reihen durch "/" getrennt, Zahlen stehen für leere Felder.
# GROSSBUCHSTABEN = Rot, kleinbuchstaben = Schwarz.
#
# Die beiden "-" sind Platzhalter: im Schach-FEN stehen dort Rochaderechte und
# En-passant-Feld. Xiangqi kennt beides nicht, das Feld bleibt aber erhalten,
# damit gängige Tools/Datenbanken den String lesen können.
#
# Achtung: die Buchstaben hier folgen der internationalen Xiangqi-Konvention
# und sind bewusst *andere* als die ASCII-Symbole in Board.__str__ (dort geht
# es um Lesbarkeit im Terminal, hier um Austauschbarkeit).
# --------------------------------------------------------------------------

_TYPE_TO_LETTER = {
    PieceType.GENERAL: "k",
    PieceType.ADVISOR: "a",
    PieceType.ELEPHANT: "b",
    PieceType.HORSE: "n",
    PieceType.CHARIOT: "r",
    PieceType.CANNON: "c",
    PieceType.SOLDIER: "p",
}
_LETTER_TO_TYPE = {letter: ptype for ptype, letter in _TYPE_TO_LETTER.items()}

START_FEN = "rnbakabnr/9/1c5c1/p1p1p1p1p/9/9/P1P1P1P1P/1C5C1/9/RNBAKABNR w - - 0 1"


def board_to_fen(
    board: Board,
    side_to_move: Color = Color.RED,
    halfmove_clock: int = 0,
    fullmove_number: int = 1,
) -> str:
    """Serialisiert eine Stellung als FEN-String."""
    rows: list[str] = []
    for row in range(Board.ROWS):
        parts: list[str] = []
        empty = 0
        for col in range(Board.COLS):
            piece = board.piece_at(row, col)
            if piece is None:
                empty += 1
                continue
            if empty:
                parts.append(str(empty))
                empty = 0
            letter = _TYPE_TO_LETTER[piece.type]
            parts.append(letter.upper() if piece.color == Color.RED else letter)
        if empty:
            parts.append(str(empty))
        rows.append("".join(parts))

    side = "w" if side_to_move == Color.RED else "b"
    return f"{'/'.join(rows)} {side} - - {halfmove_clock} {fullmove_number}"


def fen_to_board(fen: str) -> tuple[Board, Color, int, int]:
    """
    Liest einen FEN-String und gibt (Board, am Zug, Halbzüge, Zugnummer) zurück.

    Fehlende hintere Felder werden mit Standardwerten aufgefüllt, damit auch
    verkürzte FENs (nur Stellung + Farbe) funktionieren.
    """
    fields = fen.strip().split()
    if not fields:
        raise ValueError("Leerer FEN-String")

    placement = fields[0]
    ranks = placement.split("/")
    if len(ranks) != Board.ROWS:
        raise ValueError(f"FEN muss {Board.ROWS} Reihen haben, hat aber {len(ranks)}")

    board = Board()
    for row, rank in enumerate(ranks):
        col = 0
        for char in rank:
            if char.isdigit():
                col += int(char)
            else:
                ptype = _LETTER_TO_TYPE.get(char.lower())
                if ptype is None:
                    raise ValueError(f"Unbekanntes Figurenzeichen: {char!r}")
                color = Color.RED if char.isupper() else Color.BLACK
                if col >= Board.COLS:
                    raise ValueError(f"Reihe {row} ist zu lang: {rank!r}")
                board.grid[row][col] = Piece(ptype, color)
                col += 1
        if col != Board.COLS:
            raise ValueError(f"Reihe {row} beschreibt {col} statt {Board.COLS} Felder")

    side_to_move = Color.BLACK if len(fields) > 1 and fields[1] == "b" else Color.RED
    halfmove_clock = int(fields[4]) if len(fields) > 4 else 0
    fullmove_number = int(fields[5]) if len(fields) > 5 else 1
    return board, side_to_move, halfmove_clock, fullmove_number


# --------------------------------------------------------------------------
# Zug-Notation
#
# Für Züge wird bewusst kein traditionelles chinesisches Format verwendet,
# sondern eine simple Koordinaten-Schreibweise "r1c1r2c2" (z.B. "9070").
# Sie ist eindeutig, trivial zu parsen und reicht für Tests, CLI und später
# die API völlig aus.
# --------------------------------------------------------------------------

def move_to_str(move: Move) -> str:
    (r1, c1), (r2, c2) = move
    return f"{r1}{c1}{r2}{c2}"


def str_to_move(text: str) -> Move:
    digits = [ch for ch in text if ch.isdigit()]
    if len(digits) != 4:
        raise ValueError(f"Zug muss vier Koordinaten enthalten, bekommen: {text!r}")
    r1, c1, r2, c2 = (int(d) for d in digits)
    return ((r1, c1), (r2, c2))