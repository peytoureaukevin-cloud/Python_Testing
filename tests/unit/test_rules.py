import pytest

import server


@pytest.mark.parametrize('name,index', [('Club A', 0), ('Club B', 1), ('Unknown', None), (None, None)])
def test_find_by_name(client, name, index):
    expected = server.clubs[index] if index is not None else None
    assert server.find_by_name(server.clubs, name) == expected


@pytest.mark.parametrize('index,expected', [(0, False), (1, True)])
def test_upcoming_competition(client, index, expected):
    assert server.competition_is_upcoming(server.competitions[index]) is expected


@pytest.mark.parametrize('points,capacity,reserved,expected', [
    (30, 20, 0, 12), (3, 20, 0, 3), (30, 4, 0, 4), (30, 0, 0, 0),
    (30, 20, 8, 4), (30, 20, 12, 0), (0, 20, 0, 0),
    (30, 20, 11, 1), (10, 4, 10, 2), (1, 4, 10, 1),
])
def test_booking_limit(client, points, capacity, reserved, expected):
    club = server.clubs[0]
    competition = server.competitions[1]
    club['points'] = points
    competition['numberOfPlaces'] = capacity
    server.bookings[('Future', 'Club A')] = reserved
    assert server.booking_limit(competition, club) == expected


@pytest.mark.parametrize('points,capacity,reserved,expected', [
    ('30', '20', 0, 12), ('3', '20', 0, 3), ('30', '4', 0, 4),
    ('30', '20', 8, 4), ('0', '20', 0, 0), ('30', '0', 0, 0),
])
def test_booking_limit_reads_json_strings(client, points, capacity, reserved, expected):
    club = server.clubs[0]
    competition = server.competitions[1]
    club['points'] = points
    competition['numberOfPlaces'] = capacity
    server.bookings[('Future', 'Club A')] = reserved
    assert server.booking_limit(competition, club) == expected
