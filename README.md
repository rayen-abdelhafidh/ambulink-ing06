# AmbuLink – Test PFE ING-06 : API + base de données avec Docker Compose

Démo minimale d'un service de suivi de flotte pour la plateforme cloud-native AmbuLink (500+ ambulances).
**Toutes les données sont fictives** (plaques `DEMO-xxx`, positions inventées autour de Sfax).

- `docker-compose.yml` : API **FastAPI** + **PostgreSQL 16**
- `Plan_deploiement_ING-06.pdf` : plan de déploiement d'une page (environnements, mise à l'échelle, supervision, sauvegardes)

## Lancer

```bash
cp .env.example .env          # puis changer POSTGRES_PASSWORD
docker compose up -d --build
curl localhost:8000/health    # {"status":"ok","db":"ok"}
```

Documentation interactive : http://localhost:8000/docs

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/health` | Santé de l'API et de la base |
| GET | `/ambulances?status=disponible` | Liste, filtrable par statut |
| GET | `/ambulances/{id}` | Détail d'une ambulance |
| PUT | `/ambulances/{id}/position` | Mise à jour GPS `{"lat":..,"lon":..}` |
| PUT | `/ambulances/{id}/status` | `disponible` / `en_mission` / `hors_service` |

Sauvegarde : `sh scripts/backup.sh` (pg_dump compressé, rétention 7 jours).
Arrêt : `docker compose down` (ajouter `-v` pour supprimer les données).

## Choix techniques

| Choix | Pourquoi |
|---|---|
| `depends_on: condition: service_healthy` + healthcheck `pg_isready` | L'API ne démarre qu'une fois la base prête, ce qui évite les erreurs de connexion au démarrage. |
| Volume nommé `db_data` | Les données survivent au redémarrage ou à la recréation des conteneurs. |
| Réseau `backend`, base sans `ports:` | PostgreSQL n'est pas exposé hors de l'hôte ; seule l'API l'est. |
| Secrets via `.env` (ignoré par Git), `${POSTGRES_PASSWORD:?}` | Aucun mot de passe dans le dépôt ; le Compose refuse de démarrer sans mot de passe. |
| Image `python:3.12-slim`, utilisateur non-root, `HEALTHCHECK` | Image légère et surface d'attaque réduite ; Docker et Kubernetes savent si l'API est saine. |
| API sans état + pool de connexions | Permet d'ajouter des réplicas derrière un load balancer (voir le plan). |
| Limites CPU/mémoire, rotation des logs | Un service ne peut pas saturer l'hôte, et le disque ne se remplit pas de logs. |
| Contraintes `CHECK` et index sur `status` | Intégrité des statuts garantie par la base ; filtre rapide. |

## Structure

```
api/        main.py, Dockerfile, requirements.txt
db/         init.sql (schéma + données fictives)
scripts/    backup.sh
docker-compose.yml  .env.example  Plan_deploiement_ING-06.pdf
```

Auteur : Rayen Ben Abdelhafidh – ENET'Com Sfax
