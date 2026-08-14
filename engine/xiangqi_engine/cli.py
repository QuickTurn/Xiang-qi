"""
Minimale Kommandozeilen-Oberfläche: `python -m xiangqi_engine.cli`

Erfüllt das Phasenziel "ein Spiel komplett ohne Frontend durchspielen können".
Eingabe eines Zuges als vier Koordinaten, z.B. "9070" oder "9,0 7,0".
Weitere Befehle: `moves <r> <c>` (Züge einer Figur), `fen`, `undo` ist bewusst
nicht dabei — dafür fehlt bisher die Undo-Logik.

Nur für anfangaszwecke benutzt sonst nichtmehr
"""

from __future__ import annotations

from .board import Color
from .game import Game
from .notation import move_to_str, str_to_move
from .rules import Result, legal_moves_from


def _describe(result: Result) -> str:
    if result == Result.RED_WINS:
        return "Rot gewinnt."
    if result == Result.BLACK_WINS:
        return "Schwarz gewinnt."
    return "Partie läuft."


def main() -> None:
    game = Game()
    print(game)

    while not game.is_over():
        side = "Rot" if game.side_to_move == Color.RED else "Schwarz"
        check = " (Schach!)" if game.is_check() else ""
        try:
            raw = input(f"\n{side} am Zug{check} > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAbgebrochen.")
            return

        if raw in {"quit", "exit"}:
            return
        if raw == "fen":
            print(game.to_fen())
            continue
        if raw.startswith("moves"):
            parts = [p for p in raw.replace(",", " ").split()[1:]]
            if len(parts) != 2:
                print("Benutzung: moves <reihe> <spalte>")
                continue
            row, col = int(parts[0]), int(parts[1])
            options = legal_moves_from(game.board, row, col)
            print(" ".join(move_to_str(m) for m in options) or "keine Züge")
            continue

        try:
            game.play(str_to_move(raw))
        except ValueError as error:
            print(f"Ungültig: {error}")
            continue

        print()
        print(game)

    print(f"\nSpielende: {_describe(game.result())}")


if __name__ == "__main__":
    main()