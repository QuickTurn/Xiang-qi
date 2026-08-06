from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Color(Enum):
    RED = "red"
    BLACK = "black"


class PieceType(Enum):
    #Andere Sprachen schonmal zur sicherheit tranlation hier halten für später
    GENERAL = "general"    # 帥 / 將  – der "König", bleibt im Palast
    ADVISOR = "advisor"    # 仕 / 士  – Berater, bleibt im Palast
    ELEPHANT = "elephant"  # 相 / 象  – Elefant, darf den Fluss nicht überqueren
    HORSE = "horse"        # 傌 / 馬  – Pferd
    CHARIOT = "chariot"    # 俥 / 車  – Wagen (wie der Turm im Schach)
    CANNON = "cannon"      # 炮 / 砲  – Kanone
    SOLDIER = "soldier"    # 兵 / 卒  – Soldat


@dataclass(frozen=True)
class Piece:
    type: PieceType
    color: Color


class Board:
    ROWS = 10
    COLS = 9

    def __init__(self) -> None:
        self.grid: list[list[Optional[Piece]]] = [
            [None] * self.COLS for _ in range(self.ROWS)
        ]

    @classmethod
    def initial(cls) -> "Board":
        board = cls()
        board._setup_pieces()
        return board

    def _setup_pieces(self) -> None:
        back_rank = [
            PieceType.CHARIOT, PieceType.HORSE, PieceType.ELEPHANT,
            PieceType.ADVISOR, PieceType.GENERAL, PieceType.ADVISOR,
            PieceType.ELEPHANT, PieceType.HORSE, PieceType.CHARIOT,
        ]

        # Schwarz (oben)
        for col, ptype in enumerate(back_rank):
            self.grid[0][col] = Piece(ptype, Color.BLACK)
        self.grid[2][1] = Piece(PieceType.CANNON, Color.BLACK)
        self.grid[2][7] = Piece(PieceType.CANNON, Color.BLACK)
        for col in range(0, self.COLS, 2):  # Soldaten auf jeder zweiten Spalte
            self.grid[3][col] = Piece(PieceType.SOLDIER, Color.BLACK)

        # Rot (unten)
        for col, ptype in enumerate(back_rank):
            self.grid[9][col] = Piece(ptype, Color.RED)
        self.grid[7][1] = Piece(PieceType.CANNON, Color.RED)
        self.grid[7][7] = Piece(PieceType.CANNON, Color.RED)
        for col in range(0, self.COLS, 2):
            self.grid[6][col] = Piece(PieceType.SOLDIER, Color.RED)


    def is_inside(self, row: int, col: int) -> bool:
        return 0 <= row < self.ROWS and 0 <= col < self.COLS

    def piece_at(self, row: int, col: int) -> Optional[Piece]:
        return self.grid[row][col]


    _SYMBOLS = {
        PieceType.GENERAL: "G",
        PieceType.ADVISOR: "A",
        PieceType.ELEPHANT: "E",
        PieceType.HORSE: "H",
        PieceType.CHARIOT: "R",
        PieceType.CANNON: "C",
        PieceType.SOLDIER: "S",
    }

    def _symbol(self, piece: Piece) -> str:
        # Ein Buchstabe pro Figur: GROSS = Rot, klein = Schwarz.
        letter = self._SYMBOLS[piece.type]
        return letter.upper() if piece.color == Color.RED else letter.lower()

    def __str__(self) -> str:
        header = "    " + " ".join(str(c) for c in range(self.COLS))
        lines = [header]
        for row in range(self.ROWS):
            cells = []
            for col in range(self.COLS):
                piece = self.grid[row][col]
                cells.append(self._symbol(piece) if piece else ".")
            lines.append(f"{row:>2}  " + " ".join(cells))
            # Der Fluss liegt zwischen Reihe 4 und 5.
            if row == 4:
                lines.append("    " + "- " * self.COLS + " (Fluss / 楚河漢界)")
        return "\n".join(lines)


if __name__ == "__main__":
    print(Board.initial())