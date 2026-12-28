import json
from datetime import datetime
from threading import Lock
from flask import Flask,render_template,request,redirect,flash,url_for


def loadClubs():
    with open('clubs.json') as c:
         listOfClubs = json.load(c)['clubs']
         return listOfClubs


def loadCompetitions():
    with open('competitions.json') as comps:
         listOfCompetitions = json.load(comps)['competitions']
         return listOfCompetitions


app = Flask(__name__)
app.secret_key = 'something_special'

competitions = loadCompetitions()
clubs = loadClubs()
bookings = {}
booking_lock = Lock()
MAX_PLACES_PER_CLUB = 12


def booking_limit(competition, club):
    reserved = bookings.get((competition['name'], club['name']), 0)
    return max(0, min(
        MAX_PLACES_PER_CLUB - reserved,
        int(competition['numberOfPlaces']),
        int(club['points']),
    ))


app.jinja_env.globals['booking_limit'] = booking_limit

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/showSummary',methods=['POST'])
def showSummary():
    email = request.form.get('email', '').strip()
    club = next((club for club in clubs if club['email'] == email), None)
    if club is None:
        flash('Please enter a registered club email address.')
        return redirect(url_for('index'))

    return render_template('welcome.html',club=club,competitions=competitions)


def competition_is_upcoming(competition):
    return datetime.fromisoformat(competition['date']) > datetime.now()


app.jinja_env.globals['competition_is_upcoming'] = competition_is_upcoming


@app.route('/book/<competition>/<club>')
def book(competition,club):
    foundClub = find_by_name(clubs, club)
    foundCompetition = find_by_name(competitions, competition)
    if foundClub and foundCompetition:
        if not competition_is_upcoming(foundCompetition):
            flash('This competition has already taken place.')
            return render_template('welcome.html', club=foundClub, competitions=competitions)
        maximum = booking_limit(foundCompetition, foundClub)
        if maximum < 1:
            flash('No places can be booked by this club for this competition.')
            return render_template('welcome.html', club=foundClub, competitions=competitions)
        return render_template('booking.html', club=foundClub, competition=foundCompetition, maximum=maximum)
    else:
        flash("Something went wrong-please try again")
        return redirect(url_for('index'))


def find_by_name(records, name):
    return next((record for record in records if record['name'] == name), None)


@app.route('/purchasePlaces', methods=['POST'])
def purchasePlaces():
    competition = find_by_name(competitions, request.form.get('competition'))
    club = find_by_name(clubs, request.form.get('club'))
    if competition is None or club is None:
        flash('Please select a valid club and competition.')
        return redirect(url_for('index'))

    if not competition_is_upcoming(competition):
        flash('This competition has already taken place.')
        return render_template('welcome.html', club=club, competitions=competitions)

    try:
        places_required = int(request.form.get('places', ''))
    except ValueError:
        places_required = 0

    if places_required < 1:
        flash('Please enter a positive number of places.')
        return render_template('welcome.html', club=club, competitions=competitions)

    with booking_lock:
        key = (competition['name'], club['name'])
        already_booked = bookings.get(key, 0)
        if already_booked + places_required > MAX_PLACES_PER_CLUB:
            flash('A club may book at most 12 places per competition.')
            return render_template('welcome.html', club=club, competitions=competitions)

        available = int(competition['numberOfPlaces'])
        if places_required > available:
            flash('There are not enough places available.')
            return render_template('welcome.html', club=club, competitions=competitions)

        if places_required > int(club['points']):
            flash('Your club does not have enough points.')
            return render_template('welcome.html', club=club, competitions=competitions)

        competition['numberOfPlaces'] = available - places_required
        club['points'] = int(club['points']) - places_required
        bookings[key] = already_booked + places_required
    flash(f'Booking complete: {places_required} place(s) reserved.')
    return render_template('welcome.html', club=club, competitions=competitions)


@app.route('/points')
def points():
    return render_template('points.html', clubs=clubs)


@app.route('/logout')
def logout():
    return redirect(url_for('index'))