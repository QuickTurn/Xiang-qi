from __future__ import annotations

from dataclasses import dataclass, field

from .board import Board, Color, opponent
from .moves import Move
from .notation import board_to_fen, fen_to_board
from .rules import Result, apply_move, game_result, is_in_check, legal_moves


@dataclass
class Game:
    """
    Ein laufendes Spiel: Brett + wer am Zug ist + Historie.
    """

    board: Board = field(default_factory=Board.initial)
    side_to_move: Color = Color.RED
    halfmove_clock: int = 0   # Halbzüge seit dem letzten Schlagzug
    fullmove_number: int = 1
    history: list[Move] = field(default_factory=list)

    @classmethod
    def from_fen(cls, fen: str) -> "Game":
        board, side_to_move, halfmove_clock, fullmove_number = fen_to_board(fen)
        return cls(
            board=board,
            side_to_move=side_to_move,
            halfmove_clock=halfmove_clock,
            fullmove_number=fullmove_number,
        )

    def to_fen(self) -> str:
        return board_to_fen(
            self.board, self.side_to_move, self.halfmove_clock, self.fullmove_number
        )

    def legal_moves(self) -> list[Move]:
        return legal_moves(self.board, self.side_to_move)

    def is_check(self) -> bool:
        return is_in_check(self.board, self.side_to_move)

    def result(self) -> Result:
        return game_result(self.board, self.side_to_move)

    def is_over(self) -> bool:
        return self.result() != Result.ONGOING

    def play(self, move: Move) -> None:
        """Führt einen Zug aus. Wirft ValueError, wenn er nicht legal ist."""
        if move not in self.legal_moves():
            raise ValueError(f"Illegaler Zug: {move}")

        captured = self.board.piece_at(*move[1]) is not None
        self.board = apply_move(self.board, move)
        self.history.append(move)

        self.halfmove_clock = 0 if captured else self.halfmove_clock + 1
        if self.side_to_move == Color.BLACK:
            # Eine volle Zugnummer ist Rot + Schwarz; Rot beginnt.
            self.fullmove_number += 1
        self.side_to_move = opponent(self.side_to_move)

    def __str__(self) -> str:
        return str(self.board)