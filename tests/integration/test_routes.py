import pytest

import server


def purchase(client, places, competition='Future', club='Club A'):
    return client.post('/purchasePlaces', data={
        'places': places, 'competition': competition, 'club': club,
    }, follow_redirects=True)


def test_email_flow_and_logout(client):
    response = client.post('/showSummary', data={'email': 'none@example.com'}, follow_redirects=True)
    assert b'Please enter a registered club email address.' in response.data
    response = client.post('/showSummary', data={'email': 'a@example.com'})
    assert b'Welcome, a@example.com' in response.data
    assert b'Past' in response.data and b'Future' in response.data
    assert b'Registration Portal' in client.get('/logout', follow_redirects=True).data


def test_public_board_updates_and_booking_form_shows_limit(client):
    assert b'Club B' in client.get('/points').data
    assert b'max="12"' in client.get('/book/Future/Club%20A').data
    assert b'Booking complete: 8 place(s) reserved.' in purchase(client, 8).data
    assert b'<td>22</td>' in client.get('/points').data
    assert b'max="4"' in client.get('/book/Future/Club%20A').data
    assert b'Booking complete: 4 place(s) reserved.' in purchase(client, 4).data
    assert server.competitions[1]['numberOfPlaces'] == 8
    assert b'at most 12 places' in purchase(client, 1).data
    assert b'No places can be booked' in client.get('/book/Future/Club%20A').data
    assert server.clubs[0]['points'] == 18


@pytest.mark.parametrize('places,competition,club,message', [
    (1, 'Past', 'Club A', b'already taken place'),
    (4, 'Future', 'Club B', b'not have enough points'),
    (13, 'Future', 'Club A', b'at most 12 places'),
    ('oops', 'Future', 'Club A', b'positive number'),
    (0, 'Future', 'Club A', b'positive number'),
    (-1, 'Future', 'Club A', b'positive number'),
    (1, 'Missing', 'Club A', b'valid club and competition'),
])
def test_rejected_booking_changes_nothing(client, places, competition, club, message):
    assert message in purchase(client, places, competition, club).data
    assert [c['points'] for c in server.clubs] == [30, 3]
    assert [c['numberOfPlaces'] for c in server.competitions] == [20, 20]
    assert server.bookings == {}


def test_capacity_check(client):
    server.competitions[1]['numberOfPlaces'] = 1
    assert b'not enough places available' in purchase(client, 2).data
    assert server.competitions[1]['numberOfPlaces'] == 1
    assert b'Booking complete' in purchase(client, 1).data
    assert server.competitions[1]['numberOfPlaces'] == 0


def test_booking_page_for_past_or_unknown_competition(client):
    assert b'already taken place' in client.get('/book/Past/Club%20A').data
    result = client.get('/book/Missing/Club%20A', follow_redirects=True)
    assert b'Something went wrong' in result.data
