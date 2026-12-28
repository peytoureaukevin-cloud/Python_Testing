from datetime import datetime, timedelta

import pytest

import server


@pytest.fixture
def client(monkeypatch):
    yesterday = datetime.now() - timedelta(days=1)
    tomorrow = datetime.now() + timedelta(days=1)
    monkeypatch.setattr(server, 'competitions', [
        {'name': 'Past', 'date': yesterday.isoformat(), 'numberOfPlaces': 20},
        {'name': 'Future', 'date': tomorrow.isoformat(), 'numberOfPlaces': 20},
    ])
    monkeypatch.setattr(server, 'clubs', [
        {'name': 'Club A', 'email': 'a@example.com', 'points': 30},
        {'name': 'Club B', 'email': 'b@example.com', 'points': 3},
    ])
    monkeypatch.setattr(server, 'bookings', {})
    monkeypatch.setitem(server.app.config, 'TESTING', True)
    return server.app.test_client()
