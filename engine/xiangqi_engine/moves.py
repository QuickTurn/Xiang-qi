from __future__ import annotations

from .board import (
    RIVER_LOWER_ROW,
    RIVER_UPPER_ROW,
    Board,
    Color,
    PieceType,
    is_in_palace,
)

Move = tuple[tuple[int, int], tuple[int, int]]

# Richtungen als (d_row, d_col). Reihe 0 ist oben, d_row = +1 geht also nach unten.
_ORTHOGONAL = ((-1, 0), (1, 0), (0, -1), (0, 1))
_DIAGONAL = ((-1, -1), (-1, 1), (1, -1), (1, 1))

# Blickrichtung der Soldaten: Rot steht unten und läuft nach oben (kleinere
# Reihenindizes), Schwarz umgekehrt.
_FORWARD = {Color.RED: -1, Color.BLACK: +1}


def generate_moves(board: Board, row: int, col: int) -> list[Move]:

    piece = board.piece_at(row, col)
    if piece is None:
        return []

    generator = _GENERATORS[piece.type]
    return generator(board, row, col, piece.color)


def generate_all_moves(board: Board, color: Color) -> list[Move]:
    """Alle pseudo-legalen Züge einer Farbe."""
    moves: list[Move] = []
    for row, col, _piece in board.pieces_of(color):
        moves.extend(generate_moves(board, row, col))
    return moves


def _can_move_to(board: Board, row: int, col: int, color: Color) -> bool:
    """
    Darf eine Figur der Farbe `color` auf (row, col) landen?

    Nur für Schrittfiguren gedacht (General, Berater, Elefant, Pferd, Soldat):
    Feld muss auf dem Brett liegen und leer oder gegnerisch besetzt sein.
    """
    if not board.is_inside(row, col):
        return False
    target = board.piece_at(row, col)
    return target is None or target.color != color


def _has_crossed_river(row: int, color: Color) -> bool:
    """Steht eine Figur dieser Farbe bereits in der gegnerischen Hälfte?"""
    if color == Color.RED:
        return row <= RIVER_UPPER_ROW
    return row >= RIVER_LOWER_ROW


def _chariot_moves(board: Board, row: int, col: int, color: Color) -> list[Move]:
    """Wagen: beliebig weit orthogonal, bis etwas im Weg steht."""
    moves: list[Move] = []

    for d_row, d_col in _ORTHOGONAL:
        r, c = row + d_row, col + d_col
        while board.is_inside(r, c):
            target = board.piece_at(r, c)
            if target is None:
                moves.append(((row, col), (r, c)))
            else:
                if target.color != color:
                    moves.append(((row, col), (r, c)))
                break
            r += d_row
            c += d_col

    return moves


def _cannon_moves(board: Board, row: int, col: int, color: Color) -> list[Move]:
    """
    Kanone: zieht wie der Wagen, schlägt aber nur über einen "Schirm" hinweg.

    Pro Richtung also zwei Phasen:
    1) Solange leere Felder kommen: das sind gültige Zugfelder (ohne Schlagen).
    2) Die erste Figur ist der Schirm. Dahinter wird die *nächste* Figur
       gesucht: ist sie gegnerisch, darf sie geschlagen werden — alles danach
       ist gesperrt.
    """
    moves: list[Move] = []

    for d_row, d_col in _ORTHOGONAL:
        r, c = row + d_row, col + d_col

        # Phase 1: freie Felder
        while board.is_inside(r, c) and board.piece_at(r, c) is None:
            moves.append(((row, col), (r, c)))
            r += d_row
            c += d_col

        if not board.is_inside(r, c):
            continue  # Brettrand erreicht, kein Schirm vorhanden

        # Phase 2: hinter dem Schirm die erste Figur suchen
        r += d_row
        c += d_col
        while board.is_inside(r, c):
            target = board.piece_at(r, c)
            if target is not None:
                if target.color != color:
                    moves.append(((row, col), (r, c)))
                break  # egal ob eigen oder gegnerisch: hier ist Schluss
            r += d_row
            c += d_col

    return moves


# --------------------------------------------------------------------------
# Schrittfiguren
# --------------------------------------------------------------------------

def _horse_moves(board: Board, row: int, col: int, color: Color) -> list[Move]:
    """
    Pferd: erst ein Feld orthogonal, dann eins diagonal nach außen.

    Anders als im westlichen Schach kann das Pferd blockiert werden: steht auf
    dem orthogonalen Zwischenfeld eine Figur, fallen beide
    Zielfelder dieser Richtung weg.
    """
    moves: list[Move] = []

    for d_row, d_col in _ORTHOGONAL:
        leg_row, leg_col = row + d_row, col + d_col
        if not board.is_inside(leg_row, leg_col):
            continue
        if board.piece_at(leg_row, leg_col) is not None:
            continue  # Bein blockiert

        if d_row != 0:
            # senkrechtes Bein -> Ziele seitlich versetzt
            targets = ((row + 2 * d_row, col - 1), (row + 2 * d_row, col + 1))
        else:
            # waagrechtes Bein -> Ziele nach oben/unten versetzt
            targets = ((row - 1, col + 2 * d_col), (row + 1, col + 2 * d_col))

        for t_row, t_col in targets:
            if _can_move_to(board, t_row, t_col, color):
                moves.append(((row, col), (t_row, t_col)))

    return moves


def _elephant_moves(board: Board, row: int, col: int, color: Color) -> list[Move]:
    """
    Elefant: genau zwei Felder diagonal, darf den Fluss nie überqueren.

    Auch er ist blockierbar: liegt auf dem diagonalen Zwischenfeld 
    eine Figur, ist der Zug nicht möglich.
    """
    moves: list[Move] = []

    for d_row, d_col in _DIAGONAL:
        eye_row, eye_col = row + d_row, col + d_col
        t_row, t_col = row + 2 * d_row, col + 2 * d_col

        if not board.is_inside(t_row, t_col):
            continue
        if board.piece_at(eye_row, eye_col) is not None:
            continue  # Auge blockiert
        if _has_crossed_river(t_row, color):
            continue  # Elefant bleibt in der eigenen Hälfte
        if _can_move_to(board, t_row, t_col, color):
            moves.append(((row, col), (t_row, t_col)))

    return moves


def _advisor_moves(board: Board, row: int, col: int, color: Color) -> list[Move]:
    """Berater: ein Feld diagonal, bleibt im Palast."""
    moves: list[Move] = []

    for d_row, d_col in _DIAGONAL:
        t_row, t_col = row + d_row, col + d_col
        if not is_in_palace(t_row, t_col, color):
            continue
        if _can_move_to(board, t_row, t_col, color):
            moves.append(((row, col), (t_row, t_col)))

    return moves


def _general_moves(board: Board, row: int, col: int, color: Color) -> list[Move]:
    """
    General: ein Feld orthogonal, bleibt im Palast.

    Die Regel "die beiden Generäle dürfen sich nicht direkt gegenüberstehen"
    steht bewusst *nicht* hier sondern in (rules.py) geprüft.
    """
    moves: list[Move] = []

    for d_row, d_col in _ORTHOGONAL:
        t_row, t_col = row + d_row, col + d_col
        if not is_in_palace(t_row, t_col, color):
            continue
        if _can_move_to(board, t_row, t_col, color):
            moves.append(((row, col), (t_row, t_col)))

    return moves


def _soldier_moves(board: Board, row: int, col: int, color: Color) -> list[Move]:
    """
    Soldat: immer ein Feld vorwärts, niemals zurück.
    Nach dem Überqueren des Flusses zusätzlich seitwärts.
    """
    moves: list[Move] = []
    forward = _FORWARD[color]

    candidates = [(row + forward, col)]
    if _has_crossed_river(row, color):
        candidates.append((row, col - 1))
        candidates.append((row, col + 1))

    for t_row, t_col in candidates:
        if _can_move_to(board, t_row, t_col, color):
            moves.append(((row, col), (t_row, t_col)))

    return moves


# Dispatch-Tabelle statt if-Kette: bei sieben Figurentypen ist das Nachschlagen
# kürzer, schneller und lässt sich nicht versehentlich "durchfallen" lassen.
# Muss nach den Funktionsdefinitionen stehen.
_GENERATORS = {
    PieceType.CHARIOT: _chariot_moves,
    PieceType.CANNON: _cannon_moves,
    PieceType.HORSE: _horse_moves,
    PieceType.ELEPHANT: _elephant_moves,
    PieceType.ADVISOR: _advisor_moves,
    PieceType.GENERAL: _general_moves,
    PieceType.SOLDIER: _soldier_moves,
}