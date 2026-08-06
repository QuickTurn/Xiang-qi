from __future__ import annotations

from .board import Board, Color, PieceType

Move = tuple[tuple[int, int], tuple[int, int]]


def generate_moves(board: Board, row: int, col: int) -> list[Move]:
    piece = board.piece_at(row, col)
    if piece is None:
        return []

    if piece.type == PieceType.CHARIOT:
        return _chariot_moves(board, row, col, piece.color)

    return []


def _chariot_moves(board: Board, row: int, col: int, color: Color) -> list[Move]:
    moves: list[Move] = []

    for d_row, d_col in ((-1, 0), (1, 0), (0, -1), (0, 1)):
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