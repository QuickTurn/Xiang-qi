import pytest

from xiangqi_engine.board import Color, PieceType
from xiangqi_engine.game import Game
from xiangqi_engine.notation import START_FEN
from xiangqi_engine.rules import Result


def test_new_game_starts_with_red_and_start_fen():
    game = Game()
    assert game.side_to_move == Color.RED
    assert game.to_fen() == START_FEN
    assert game.is_over() is False


def test_play_switches_side_and_records_history():
    game = Game()
    game.play(((6, 0), (5, 0)))

    assert game.side_to_move == Color.BLACK
    assert game.history == [((6, 0), (5, 0))]
    assert game.board.piece_at(5, 0).type == PieceType.SOLDIER
    assert game.halfmove_clock == 1
    assert game.fullmove_number == 1  # erst nach Schwarz erhöht sich die Zugnummer

    game.play(((3, 0), (4, 0)))
    assert game.fullmove_number == 2


def test_illegal_move_raises():
    game = Game()
    with pytest.raises(ValueError):
        game.play(((6, 0), (4, 0)))  # Soldat zieht zwei Felder


def test_capture_resets_halfmove_clock():
    game = Game()
    for move in (((6, 0), (5, 0)), ((3, 0), (4, 0)), ((5, 0), (4, 0))):
        game.play(move)

    assert game.halfmove_clock == 0  # letzter Zug war ein Schlagzug
    assert game.board.piece_at(4, 0).color == Color.RED


def test_game_from_fen_detects_finished_position():
    # Dieselbe Mattstellung wie in test_rules, hier über FEN geladen.
    game = Game.from_fen("R3k4/8R/9/9/9/9/9/9/9/3K5 b - - 0 1")

    assert game.is_over() is True
    assert game.result() == Result.RED_WINS


def test_full_game_can_be_replayed_from_history():
    game = Game()
    for move in (((6, 0), (5, 0)), ((3, 0), (4, 0)), ((5, 0), (4, 0))):
        game.play(move)

    replay = Game()
    for move in game.history:
        replay.play(move)

    assert replay.to_fen() == game.to_fen()


def test_random_selfplay_stays_consistent():
    """
    Rauchtest: 200 Halbzüge zufällig spielen. Fester Seed, damit der Test
    reproduzierbar bleibt. Prüft, dass die Engine über eine ganze Partie
    hinweg nicht in einen inkonsistenten Zustand läuft.
    """
    import random

    rng = random.Random(42)
    game = Game()
    plies = 0

    while not game.is_over() and plies < 200:
        options = game.legal_moves()
        assert options  # solange nicht is_over(), muss es Züge geben
        game.play(rng.choice(options))
        plies += 1
        # Beide Generäle stehen nie direkt gegenüber
        from xiangqi_engine.rules import generals_face_each_other
        assert generals_face_each_other(game.board) is False

    assert len(game.history) == plies