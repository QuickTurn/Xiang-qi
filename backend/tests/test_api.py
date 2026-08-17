"""
Tests für die REST-API und den WebSocket-Push.

Genutzt wird Starlettes ``TestClient`` (baut auf httpx auf): er startet die App
in-process, ohne echten Server/Port — schnell und ohne Netzwerk. Der TestClient
kann auch WebSockets sprechen (``client.websocket_connect``).

Ausführen aus ``backend/``:  pytest
Voraussetzung: Engine installiert (``pip install -e ../engine``) und
``pip install -r requirements.txt``.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _new_game() -> dict:
    resp = client.post("/api/games")
    assert resp.status_code == 201
    return resp.json()


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_create_game_has_start_position():
    state = _new_game()
    assert state["side_to_move"] == "red"           # Rot beginnt
    assert state["result"] == "ongoing"
    assert state["is_over"] is False
    assert len(state["board"]) == 10                 # 10 Reihen
    assert len(state["board"][0]) == 9               # 9 Spalten
    # Grundstellung: Roter General unten mittig (Reihe 9, Spalte 4).
    assert state["board"][9][4] == {"type": "general", "color": "red"}
    # Oben (Reihe 0) steht der schwarze General.
    assert state["board"][0][4] == {"type": "general", "color": "black"}


def test_get_unknown_game_is_404():
    resp = client.get("/api/games/doesnotexist")
    assert resp.status_code == 404


def test_legal_moves_for_a_soldier():
    state = _new_game()
    gid = state["id"]
    # Roter Soldat auf (6, 0) kann in der Grundstellung ein Feld vorwärts (5, 0).
    resp = client.get(f"/api/games/{gid}/legal-moves", params={"row": 6, "col": 0})
    assert resp.status_code == 200
    body = resp.json()
    assert body["from"] == [6, 0]
    assert [5, 0] in body["targets"]


def test_play_move_updates_state_and_switches_side():
    state = _new_game()
    gid = state["id"]
    resp = client.post(f"/api/games/{gid}/moves", json={"from": [6, 0], "to": [5, 0]})
    assert resp.status_code == 200
    new_state = resp.json()
    assert new_state["side_to_move"] == "black"      # jetzt Schwarz am Zug
    assert new_state["board"][6][0] is None          # Soldat ist weg
    assert new_state["board"][5][0] == {"type": "soldier", "color": "red"}
    assert new_state["history"] == ["6050"]
    assert new_state["last_move"] == {"from": [6, 0], "to": [5, 0], "uci": "6050"}


def test_play_move_via_uci_notation():
    state = _new_game()
    gid = state["id"]
    resp = client.post(f"/api/games/{gid}/moves", json={"uci": "6050"})
    assert resp.status_code == 200
    assert resp.json()["history"] == ["6050"]


def test_illegal_move_is_409():
    state = _new_game()
    gid = state["id"]
    # Soldat kann nicht rückwärts (6,0)->(7,0).
    resp = client.post(f"/api/games/{gid}/moves", json={"from": [6, 0], "to": [7, 0]})
    assert resp.status_code == 409


def test_move_without_coords_is_422():
    state = _new_game()
    gid = state["id"]
    resp = client.post(f"/api/games/{gid}/moves", json={})
    assert resp.status_code == 422


def test_websocket_receives_state_and_broadcast():
    state = _new_game()
    gid = state["id"]
    with client.websocket_connect(f"/ws/games/{gid}") as ws:
        # 1) Direkt nach dem Verbinden kommt der aktuelle Zustand.
        first = ws.receive_json()
        assert first["type"] == "state"
        assert first["data"]["side_to_move"] == "red"
        # 2) Ein Zug über REST wird an den Socket gepusht.
        client.post(f"/api/games/{gid}/moves", json={"uci": "6050"})
        pushed = ws.receive_json()
        assert pushed["type"] == "state"
        assert pushed["data"]["history"] == ["6050"]


def test_websocket_unknown_game_closes():
    import pytest
    from starlette.websockets import WebSocketDisconnect

    # Der Server schließt mit Code 1008, noch bevor er den Socket akzeptiert.
    # Der Disconnect schlägt deshalb schon beim Verbindungsaufbau zu, nicht erst
    # beim Empfangen — die ganze with-Konstruktion muss also im raises stehen.
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/games/nope") as ws:
            ws.receive_json()
