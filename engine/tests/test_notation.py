import pytest

from xiangqi_engine.board import Board, Color, Piece, PieceType
from xiangqi_engine.notation import (
    START_FEN,
    board_to_fen,
    fen_to_board,
    move_to_str,
    str_to_move,
)


def test_start_position_matches_reference_fen():
    assert board_to_fen(Board.initial()) == START_FEN


def test_fen_roundtrip_keeps_position():
    board, side, halfmove, fullmove = fen_to_board(START_FEN)

    assert side == Color.RED
    assert (halfmove, fullmove) == (0, 1)
    assert board_to_fen(board, side, halfmove, fullmove) == START_FEN


def test_fen_reads_single_pieces_correctly():
    fen = "4k4/9/9/9/9/9/9/9/9/4K4 b - - 3 7"
    board, side, halfmove, fullmove = fen_to_board(fen)

    assert board.piece_at(0, 4) == Piece(PieceType.GENERAL, Color.BLACK)
    assert board.piece_at(9, 4) == Piece(PieceType.GENERAL, Color.RED)
    assert side == Color.BLACK
    assert (halfmove, fullmove) == (3, 7)


def test_short_fen_uses_defaults():
    board, side, halfmove, fullmove = fen_to_board("4k4/9/9/9/9/9/9/9/9/4K4")
    assert side == Color.RED
    assert (halfmove, fullmove) == (0, 1)


def test_invalid_fen_raises():
    with pytest.raises(ValueError):
        fen_to_board("4k4/9/9")          # zu wenige Reihen
    with pytest.raises(ValueError):
        fen_to_board("4x4/9/9/9/9/9/9/9/9/4K4")  # unbekannte Figur


def test_move_string_roundtrip():
    move = ((9, 0), (7, 0))
    assert move_to_str(move) == "9070"
    assert str_to_move("9070") == move
    assert str_to_move("9,0 7,0") == move


def test_invalid_move_string_raises():
    with pytest.raises(ValueError):
        str_to_move("90")