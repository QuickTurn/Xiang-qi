"""
Pydantic-Modelle für die Request-Bodies.

Pydantic validiert eingehendes JSON automatisch und gibt bei Fehlern saubere
422-Antworten zurück — wir müssen die Koordinaten also nicht von Hand prüfen.
Die *Antwort*-Struktur wird bewusst nicht als Pydantic-Modell abgebildet, sondern
in ``state.py`` als dict gebaut: Sie ist verschachtelt (10×9-Brett) und wird nur
serialisiert, nie validiert — ein dict ist dafür einfacher und direkter.
"""

from typing import Annotated, Optional

from pydantic import BaseModel, Field


class MoveRequest(BaseModel):
    """
    Ein Zug, angegeben als Start- und Zielkoordinate ``[row, col]``.

    Alternativ akzeptiert der Endpunkt auch die kompakte String-Notation
    ``"r1c1r2c2"`` über das Feld ``uci`` — praktisch für Tests und die CLI.
    Genau eines von beiden muss gesetzt sein.

    ``from`` ist in Python ein Schlüsselwort, deshalb heißt das Feld intern
    ``from_`` und wird per ``alias`` auf den JSON-Namen ``from`` gemappt.
    """

    from_: Annotated[Optional[list[int]], Field(validation_alias="from")] = None
    to: Optional[list[int]] = None
    uci: Optional[str] = None

    model_config = {"populate_by_name": True}
