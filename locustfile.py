from itertools import cycle

from locust import HttpUser, between, task

CLUBS = cycle([
    ('Simply Lift', 'john@simplylift.co'),
    ('Iron Temple', 'admin@irontemple.com'),
    ('She Lifts', 'kate@shelifts.co.uk'),
])


class ClubSecretary(HttpUser):
    wait_time = between(0.5, 1)

    def on_start(self):
        self.club, self.email = next(CLUBS)
        with self.client.post('/purchasePlaces', data={
            'club': self.club, 'competition': 'Fall Classic', 'places': 1,
        }, catch_response=True) as response:
            if 'Booking complete' not in response.text:
                response.failure('Booking confirmation missing')
            elif response.elapsed.total_seconds() > 2:
                response.failure('Points update took more than 2 s')

    @task
    def load_competitions(self):
        with self.client.post('/showSummary', data={'email': self.email},
                              catch_response=True) as response:
            if 'Fall Classic' not in response.text:
                response.failure('Competition list missing')
            elif response.elapsed.total_seconds() > 5:
                response.failure('Competition list took more than 5 s')
