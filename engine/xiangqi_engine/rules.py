from __future__ import annotations

from enum import Enum
from typing import Optional

from .board import Board, Color, PieceType, opponent
from .moves import Move, generate_all_moves, generate_moves


class Result(Enum):
    ONGOING = "ongoing"
    RED_WINS = "red_wins"
    BLACK_WINS = "black_wins"


def find_general(board: Board, color: Color) -> Optional[tuple[int, int]]:
    """Position des Generals einer Farbe, oder None (sollte im Spiel nie vorkommen)."""
    for row, col, piece in board.pieces_of(color):
        if piece.type == PieceType.GENERAL:
            return row, col
    return None


def apply_move(board: Board, move: Move) -> Board:

    (from_row, from_col), (to_row, to_col) = move
    new_board = board.copy()
    new_board.grid[to_row][to_col] = new_board.grid[from_row][from_col]
    new_board.grid[from_row][from_col] = None
    return new_board


def generals_face_each_other(board: Board) -> bool:
    """
    Stehen die beiden Generäle auf derselben Spalte ohne Figur dazwischen?
    """
    red = find_general(board, Color.RED)
    black = find_general(board, Color.BLACK)
    if red is None or black is None:
        return False

    if red[1] != black[1]:
        return False

    col = red[1]
    low, high = sorted((red[0], black[0]))
    return all(board.piece_at(row, col) is None for row in range(low + 1, high))


def is_attacked(board: Board, row: int, col: int, by_color: Color) -> bool:
    """Greift irgendeine Figur der Farbe `by_color` das Feld (row, col) an?"""
    for move in generate_all_moves(board, by_color):
        if move[1] == (row, col):
            return True
    return False


def is_in_check(board: Board, color: Color) -> bool:
    """Steht der General dieser Farbe im Schach?"""
    position = find_general(board, color)
    if position is None:
        # Kein General mehr auf dem Brett: Stellung ist verloren. Wird wie
        # Schach behandelt, damit die Legalitätsprüfung darauf reagiert.
        return True
    return is_attacked(board, position[0], position[1], opponent(color))


def is_legal(board: Board, move: Move, color: Color) -> bool:

    after = apply_move(board, move)
    if generals_face_each_other(after):
        return False
    return not is_in_check(after, color)


def legal_moves(board: Board, color: Color) -> list[Move]:
    """Alle legalen Züge einer Farbe."""
    return [m for m in generate_all_moves(board, color) if is_legal(board, m, color)]


def legal_moves_from(board: Board, row: int, col: int) -> list[Move]:
    """Alle legalen Züge der Figur auf (row, col) — praktisch fürs Frontend."""
    piece = board.piece_at(row, col)
    if piece is None:
        return []
    return [
        m for m in generate_moves(board, row, col)
        if is_legal(board, m, piece.color)
    ]


def is_checkmate(board: Board, color: Color) -> bool:
    """Schachmatt: im Schach und kein legaler Zug."""
    return is_in_check(board, color) and not legal_moves(board, color)


def is_stalemate(board: Board, color: Color) -> bool:
    """Patt: nicht im Schach, aber kein legaler Zug."""
    return not is_in_check(board, color) and not legal_moves(board, color)


def game_result(board: Board, side_to_move: Color) -> Result:
    """
    Ergebnis aus Sicht der Stellung.

    Wichtiger Unterschied zum westlichen Schach: Patt ist im Xiangqi *kein*
    Remis. Wer nicht mehr ziehen kann, verliert, deshalb reicht hier eine
    einzige Abfrage auf "keine legalen Züge".
    """
    if legal_moves(board, side_to_move):
        return Result.ONGOING
    return Result.BLACK_WINS if side_to_move == Color.RED else Result.RED_WINS