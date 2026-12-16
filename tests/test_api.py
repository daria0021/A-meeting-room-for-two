import pytest
from fastapi.testclient import TestClient

import app as app_module
from booking import BookingError, BookingService


@pytest.fixture
def client(monkeypatch):
    # каждый тест начинает с пустого расписания
    monkeypatch.setattr(app_module, "service", BookingService(["A", "B"]))
    return TestClient(app_module.app)


def book(client, booking_id, room="A", start=10, end=12):
    body = {"id": booking_id, "room": room, "start": start, "end": end}
    return client.post("/bookings", json=body)


def state(client):
    return client.get("/state").json()["active_ids"]


def test_create_and_cancel(client):
    response = book(client, "b1")
    assert response.status_code == 201
    assert response.json() == {"id": "b1"}
    assert state(client) == ["b1"]

    response = client.delete("/bookings/b1")
    assert response.status_code == 204
    assert response.content == b""
    assert state(client) == []


@pytest.mark.parametrize(
    "booking_id, room, start, end, status, code",
    [
        ("b1", "A", 14, 15, 409, "duplicate_id"),
        ("b2", "C", 10, 12, 404, "unknown_room"),
        ("b2", "A", 12, 12, 422, "invalid_interval"),
        ("b2", "A", 11, 13, 409, "overlap"),
    ],
)
def test_business_errors(client, booking_id, room, start, end, status, code):
    book(client, "b1")
    response = book(client, booking_id, room, start, end)
    assert response.status_code == status
    assert response.json() == {"detail": code}
    assert state(client) == ["b1"]


def test_cancel_not_active(client):
    response = client.delete("/bookings/nope")
    assert response.status_code == 404
    assert response.json() == {"detail": "not_active"}
    assert state(client) == []


def test_missing_field(client):
    response = client.post("/bookings", json={"id": "b1", "room": "A", "start": 10})
    assert response.status_code == 422
    assert state(client) == []


def test_broken_json(client):
    response = client.post(
        "/bookings", content="{oops", headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422


def test_control_scenario(client):
    assert book(client, "b1").status_code == 201
    assert book(client, "b2", start=11, end=12).status_code == 409
    assert state(client) == ["b1"]
    # отклонённый id b2 остался свободным
    assert book(client, "b2", start=12, end=13).status_code == 201
    assert book(client, "b3", room="B").status_code == 201
    assert client.delete("/bookings/b1").status_code == 204
    assert book(client, "b1").json() == {"detail": "duplicate_id"}
    assert book(client, "b4").status_code == 201
    assert state(client) == ["b2", "b3", "b4"]


def test_service_without_server():
    service = BookingService(["A"])
    service.create("b1", "A", 10, 12)
    with pytest.raises(BookingError):
        service.create("b2", "A", 11, 12)
    assert service.active_ids() == ["b1"]
