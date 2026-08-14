from xiangqi_engine.board import Board, Color, Piece, PieceType
from xiangqi_engine.moves import generate_moves


def _place(board: Board, row: int, col: int, ptype: PieceType, color: Color) -> None:
    board.grid[row][col] = Piece(ptype, color)


# --------------------------------------------------------------------------
# Wagen
# --------------------------------------------------------------------------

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


# --------------------------------------------------------------------------
# Kanone
# --------------------------------------------------------------------------

def test_cannon_needs_screen_to_capture():
    board = Board()
    _place(board, 5, 4, PieceType.CANNON, Color.RED)
    _place(board, 5, 6, PieceType.SOLDIER, Color.BLACK)   # Schirm
    _place(board, 5, 8, PieceType.CHARIOT, Color.BLACK)   # Ziel dahinter

    moves = generate_moves(board, 5, 4)

    assert ((5, 4), (5, 5)) in moves      # freies Feld: normaler Zug
    assert ((5, 4), (5, 6)) not in moves  # der Schirm selbst wird nicht geschlagen
    assert ((5, 4), (5, 7)) not in moves  # hinter dem Schirm nur schlagen, nicht ziehen
    assert ((5, 4), (5, 8)) in moves      # erste Figur hinter dem Schirm: schlagbar


def test_cannon_does_not_capture_own_piece_behind_screen():
    board = Board()
    _place(board, 5, 4, PieceType.CANNON, Color.RED)
    _place(board, 5, 6, PieceType.SOLDIER, Color.BLACK)  # Schirm
    _place(board, 5, 8, PieceType.CHARIOT, Color.RED)    # eigene Figur dahinter

    moves = generate_moves(board, 5, 4)
    assert ((5, 4), (5, 8)) not in moves


def test_cannon_without_screen_cannot_capture():
    board = Board()
    _place(board, 5, 4, PieceType.CANNON, Color.RED)
    _place(board, 5, 8, PieceType.CHARIOT, Color.BLACK)

    moves = generate_moves(board, 5, 4)
    assert ((5, 4), (5, 7)) in moves      # bis davor ziehen: ok
    assert ((5, 4), (5, 8)) not in moves  # ohne Schirm kein Schlagen


# --------------------------------------------------------------------------
# Pferd
# --------------------------------------------------------------------------

def test_horse_has_eight_moves_in_open_field():
    board = Board()
    _place(board, 5, 4, PieceType.HORSE, Color.RED)

    moves = generate_moves(board, 5, 4)
    assert len(moves) == 8


def test_horse_is_blocked_by_leg():
    board = Board()
    _place(board, 5, 4, PieceType.HORSE, Color.RED)
    _place(board, 4, 4, PieceType.SOLDIER, Color.BLACK)  # Bein nach oben blockiert

    moves = generate_moves(board, 5, 4)

    assert ((5, 4), (3, 3)) not in moves
    assert ((5, 4), (3, 5)) not in moves
    assert ((5, 4), (7, 3)) in moves  # andere Richtungen bleiben frei
    assert len(moves) == 6


# --------------------------------------------------------------------------
# Elefant
# --------------------------------------------------------------------------

def test_elephant_cannot_cross_river():
    board = Board()
    _place(board, 5, 2, PieceType.ELEPHANT, Color.RED)  # direkt am Fluss

    moves = generate_moves(board, 5, 2)
    targets = {move[1] for move in moves}

    assert targets == {(7, 0), (7, 4)}  # nur zurück in die eigene Hälfte


def test_elephant_is_blocked_by_eye():
    board = Board()
    _place(board, 9, 2, PieceType.ELEPHANT, Color.RED)
    _place(board, 8, 3, PieceType.SOLDIER, Color.BLACK)  # "Auge" blockiert

    moves = generate_moves(board, 9, 2)
    targets = {move[1] for move in moves}

    assert targets == {(7, 0)}


# --------------------------------------------------------------------------
# Berater & General (Palast)
# --------------------------------------------------------------------------

def test_advisor_stays_in_palace():
    board = Board()
    _place(board, 9, 3, PieceType.ADVISOR, Color.RED)

    moves = generate_moves(board, 9, 3)
    targets = {move[1] for move in moves}

    assert targets == {(8, 4)}  # (8,2) läge außerhalb des Palastes


def test_general_stays_in_palace():
    board = Board()
    _place(board, 8, 4, PieceType.GENERAL, Color.RED)

    moves = generate_moves(board, 8, 4)
    targets = {move[1] for move in moves}

    assert targets == {(7, 4), (9, 4), (8, 3), (8, 5)}


def test_general_cannot_leave_palace_upwards():
    board = Board()
    _place(board, 7, 4, PieceType.GENERAL, Color.RED)

    targets = {move[1] for move in generate_moves(board, 7, 4)}
    assert (6, 4) not in targets  # Reihe 6 liegt außerhalb des roten Palastes


# --------------------------------------------------------------------------
# Soldat
# --------------------------------------------------------------------------

def test_red_soldier_moves_only_forward_before_river():
    board = Board.initial()
    moves = generate_moves(board, 6, 0)
    assert set(moves) == {((6, 0), (5, 0))}


def test_red_soldier_may_move_sideways_after_river():
    board = Board()
    _place(board, 4, 4, PieceType.SOLDIER, Color.RED)  # Fluss überquert

    targets = {move[1] for move in generate_moves(board, 4, 4)}
    assert targets == {(3, 4), (4, 3), (4, 5)}


def test_black_soldier_moves_downwards():
    board = Board()
    _place(board, 3, 4, PieceType.SOLDIER, Color.BLACK)

    targets = {move[1] for move in generate_moves(board, 3, 4)}
    assert targets == {(4, 4)}  # noch nicht über dem Fluss, nur vorwärts


def test_soldier_never_moves_backwards():
    board = Board()
    _place(board, 6, 4, PieceType.SOLDIER, Color.BLACK)  # tief in roter Hälfte

    targets = {move[1] for move in generate_moves(board, 6, 4)}
    assert (5, 4) not in targets            # zurück Richtung Heimat: verboten
    assert targets == {(7, 4), (6, 3), (6, 5)}