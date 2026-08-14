from xiangqi_engine.board import Board, Color, Piece, PieceType
from xiangqi_engine.rules import (
    Result,
    apply_move,
    game_result,
    generals_face_each_other,
    is_checkmate,
    is_in_check,
    is_legal,
    is_stalemate,
    legal_moves,
)


def _place(board: Board, row: int, col: int, ptype: PieceType, color: Color) -> None:
    board.grid[row][col] = Piece(ptype, color)


def test_apply_move_does_not_change_original_board():
    board = Board.initial()
    after = apply_move(board, ((6, 0), (5, 0)))

    assert board.piece_at(6, 0) is not None   # Original unverändert
    assert board.piece_at(5, 0) is None
    assert after.piece_at(6, 0) is None
    assert after.piece_at(5, 0).type == PieceType.SOLDIER


def test_generals_do_not_face_each_other_in_start_position():
    assert generals_face_each_other(Board.initial()) is False


def test_generals_face_each_other_on_empty_file():
    board = Board()
    _place(board, 0, 4, PieceType.GENERAL, Color.BLACK)
    _place(board, 9, 4, PieceType.GENERAL, Color.RED)

    assert generals_face_each_other(board) is True


def test_move_that_exposes_facing_generals_is_illegal():
    board = Board()
    _place(board, 0, 4, PieceType.GENERAL, Color.BLACK)
    _place(board, 9, 4, PieceType.GENERAL, Color.RED)
    _place(board, 5, 4, PieceType.CHARIOT, Color.RED)  # steht dazwischen

    assert is_legal(board, ((5, 4), (5, 0)), Color.RED) is False  # zieht weg -> verboten
    assert is_legal(board, ((5, 4), (4, 4)), Color.RED) is True   # bleibt in der Spalte


def test_check_is_detected():
    board = Board()
    _place(board, 0, 4, PieceType.GENERAL, Color.BLACK)
    _place(board, 9, 3, PieceType.GENERAL, Color.RED)
    _place(board, 5, 4, PieceType.CHARIOT, Color.RED)

    assert is_in_check(board, Color.BLACK) is True
    assert is_in_check(board, Color.RED) is False


def test_pinned_piece_may_not_expose_own_general():
    board = Board()
    _place(board, 0, 4, PieceType.GENERAL, Color.BLACK)
    _place(board, 9, 3, PieceType.GENERAL, Color.RED)
    _place(board, 5, 4, PieceType.CHARIOT, Color.RED)
    _place(board, 3, 4, PieceType.HORSE, Color.BLACK)  # deckt den General ab

    # Das Pferd ist gefesselt: jeder Sprung öffnet die Spalte.
    horse_moves = [m for m in legal_moves(board, Color.BLACK) if m[0] == (3, 4)]
    assert horse_moves == []


def test_checkmate():
    """
    Schwarzer General auf (0,4) ist matt:
    - Wagen auf (0,0) deckt die ganze Reihe 0
    - Wagen auf (1,8) deckt die ganze Reihe 1
    Damit ist jedes Fluchtfeld des Generals angegriffen.
    """
    board = Board()
    _place(board, 0, 4, PieceType.GENERAL, Color.BLACK)
    _place(board, 9, 3, PieceType.GENERAL, Color.RED)
    _place(board, 0, 0, PieceType.CHARIOT, Color.RED)
    _place(board, 1, 8, PieceType.CHARIOT, Color.RED)

    assert is_in_check(board, Color.BLACK) is True
    assert legal_moves(board, Color.BLACK) == []
    assert is_checkmate(board, Color.BLACK) is True
    assert game_result(board, Color.BLACK) == Result.RED_WINS


def test_stalemate_counts_as_loss():
    """
    Patt ist im Xiangqi kein Remis: Schwarz steht nicht im Schach, kann aber
    nicht ziehen — und verliert deshalb.
    """
    board = Board()
    _place(board, 0, 4, PieceType.GENERAL, Color.BLACK)
    _place(board, 9, 3, PieceType.GENERAL, Color.RED)
    _place(board, 1, 0, PieceType.CHARIOT, Color.RED)  # deckt Reihe 1
    _place(board, 2, 3, PieceType.CHARIOT, Color.RED)  # deckt Spalte 3
    _place(board, 2, 5, PieceType.CHARIOT, Color.RED)  # deckt Spalte 5

    assert is_in_check(board, Color.BLACK) is False
    assert legal_moves(board, Color.BLACK) == []
    assert is_stalemate(board, Color.BLACK) is True
    assert game_result(board, Color.BLACK) == Result.RED_WINS


def test_start_position_is_ongoing():
    board = Board.initial()
    assert game_result(board, Color.RED) == Result.ONGOING


def test_start_position_has_44_legal_moves():
    """
    Bekannter Referenzwert: aus der Grundstellung hat Rot 44 legale Züge.
    Guter Gesamttest — er schlägt an, sobald irgendeine Figur zu viele oder
    zu wenige Züge erzeugt.
    """
    board = Board.initial()
    assert len(legal_moves(board, Color.RED)) == 44
    assert len(legal_moves(board, Color.BLACK)) == 44