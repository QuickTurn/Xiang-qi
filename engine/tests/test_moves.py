from xiangqi_engine.board import Board, Color, Piece, PieceType
from xiangqi_engine.moves import generate_moves


def test_chariot_from_start_corner():
    """
    In der Startaufstellung ist der Wagen unten links (9,0) eingeklemmt:
    Rechts steht das eigene Pferd, über ihm (bei 6,0) der eigene Soldat.
    Es bleiben genau zwei Züge nach oben: auf (8,0) und (7,0).
    """
    board = Board.initial()
    moves = generate_moves(board, 9, 0)
    assert set(moves) == {((9, 0), (8, 0)), ((9, 0), (7, 0))}


def test_chariot_captures_enemy_and_stops():
    # Auf leerem Brett: der Wagen schlägt den Gegner und geht nicht dahinter.
    board = Board()  # leeres Brett
    board.grid[5][4] = Piece(PieceType.CHARIOT, Color.RED)
    board.grid[5][7] = Piece(PieceType.SOLDIER, Color.BLACK)  # Gegner rechts

    moves = generate_moves(board, 5, 4)

    assert ((5, 4), (5, 6)) in moves      # leeres Feld vor dem Gegner: ok
    assert ((5, 4), (5, 7)) in moves      # Gegner schlagen: ok
    assert ((5, 4), (5, 8)) not in moves  # hinter dem Gegner: gesperrt


def test_chariot_blocked_by_own_piece():
    # Eine eigene Figur blockiert und kann nicht geschlagen werden.
    board = Board()
    board.grid[5][4] = Piece(PieceType.CHARIOT, Color.RED)
    board.grid[5][6] = Piece(PieceType.SOLDIER, Color.RED)  # eigener rechts

    moves = generate_moves(board, 5, 4)

    assert ((5, 4), (5, 5)) in moves      # bis kurz davor: ok
    assert ((5, 4), (5, 6)) not in moves  # eigenes Feld: gesperrt
    assert ((5, 4), (5, 7)) not in moves  # dahinter: gesperrt