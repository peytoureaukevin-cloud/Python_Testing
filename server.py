import json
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


@app.route('/book/<competition>/<club>')
def book(competition,club):
    foundClub = find_by_name(clubs, club)
    foundCompetition = find_by_name(competitions, competition)
    if foundClub and foundCompetition:
        return render_template('booking.html',club=foundClub,competition=foundCompetition)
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

    try:
        places_required = int(request.form.get('places', ''))
    except ValueError:
        places_required = 0

    if places_required < 1:
        flash('Please enter a positive number of places.')
        return render_template('welcome.html', club=club, competitions=competitions)

    competition['numberOfPlaces'] = int(competition['numberOfPlaces']) - places_required
    flash(f'Booking complete: {places_required} place(s) reserved.')
    return render_template('welcome.html', club=club, competitions=competitions)


# TODO: Add route for points display


@app.route('/logout')
def logout():
    return redirect(url_for('index'))