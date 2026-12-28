# Rapport Locust

Exécution locale sur Linux, Python 3.12.16, serveur Flask de développement, six utilisateurs, scénario de 15 secondes.

| Action | Requêtes | Échecs | Maximum mesuré | Seuil |
|---|---:|---:|---:|---:|
| Liste des compétitions | 112 | 0 | 10,49 ms | 5 s |
| Réservation et mise à jour des points | 6 | 0 | 13,41 ms | 2 s |

La réservation a aussi été vérifiée via son message de confirmation. Le scénario sollicite les écritures au démarrage puis les lectures pendant la mesure. Ces mesures décrivent le prototype local avec les données de démonstration. Les données brutes se trouvent dans locust.csv.
