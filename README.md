# Güdlft

Prototype Flask pour consulter les compétitions et réserver des places avec les points d'un club. Le tableau /points est public et affiche les soldes en cours.

## Lancer sur macOS ou Linux

Depuis le dossier du projet :

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
FLASK_APP=server.py .venv/bin/python -m flask run --port 5051
```

Ouvrir http://127.0.0.1:5051/. L'adresse de démonstration `john@simplylift.co` ouvre le club Simply Lift. Spring Festival est passé. Fall Classic reste disponible pour la démo. Les écritures du prototype sont en mémoire et sont réinitialisées au redémarrage.

## Tests

```sh
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest --cov=server --cov-report=term-missing --cov-report=html
```

Le rapport HTML s'ouvre dans `htmlcov/index.html`. Les cas de test utilisent leurs propres clubs et dates.

## Performances

Redémarrer le serveur de démonstration pour rétablir les soldes et les places. Dans un deuxième terminal, lancer :

```sh
.venv/bin/locust -f locustfile.py --headless -u 6 -r 6 -t 15s --host http://127.0.0.1:5051
```

Chaque utilisateur simule une réservation de démonstration, puis consulte la liste des compétitions. Le scénario vérifie la confirmation et les seuils de 2 s pour l'achat avec déduction des points et de 5 s pour la liste.

## Branches

`master` contient le code de départ. Chaque branche de travail ajoute un correctif ou une fonctionnalité à la précédente. `QA` rassemble les modifications, tests et rapports pour la revue.
