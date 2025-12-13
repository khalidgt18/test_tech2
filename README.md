# API Anomalie Adresse - Interop Fibre

API de gestion des anomalies d'adresse pour les Opérateurs d'Infrastructure (OI) conformément à la spécification Interop Fibre.

## Contexte

Cette API permet aux Opérateurs Commerciaux (OC) de signaler des anomalies d'adresse aux Opérateurs d'Infrastructure (OI). Elle est conforme au protocole Interop Fibre pour la gestion des anomalies d'adresse.

**Swagger de référence** : https://before-interop.github.io/anomalieAdresse/

## Fonctionnalités

### Workflow simplifié (implémentation du test)

- Création d'anomalie avec statut initial `ACKNOWLEDGED`
- Transition autorisée : `ACKNOWLEDGED` → `CANCELED`

### Types d'anomalies supportés

| Type | Description |
|------|-------------|
| `AnomalieAdresse.creation` | Demande de création d'adresse |
| `AnomalieAdresse.modification` | Demande de modification d'adresse |
| `AnomalieAdresse.nbLogements` | Anomalie sur le nombre de logements |
| `AnomalieAdresse.batiment` | Anomalie sur les informations de bâtiment |

## Prérequis

- Python 3.10+

## Installation

```bash
# Cloner le repository
git clone <repository-url>
cd anomalie-adresse-api

# Créer un environnement virtuel
python3 -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les dépendances
pip install -e ".[dev]"
```

Ou avec Make :

```bash
make install
```

## Lancement de l'API

### Serveur de développement

```bash
uvicorn app.main:app --reload
```

Ou avec Make :

```bash
make run
```

L'API sera disponible sur `http://127.0.0.1:8000`

### Documentation API

- Swagger UI : http://127.0.0.1:8000/docs
- ReDoc : http://127.0.0.1:8000/redoc

## Endpoints API

Base path : `/api/v2`

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/anomalie-adresse` | Créer une nouvelle anomalie |
| GET | `/anomalie-adresse` | Lister les anomalies (avec pagination) |
| GET | `/anomalie-adresse/{id}` | Récupérer une anomalie par son ID |
| PATCH | `/anomalie-adresse/{id}` | Mettre à jour le statut (annulation) |

### Exemples d'utilisation

**Créer une anomalie :**

```bash
curl -X POST "http://127.0.0.1:8000/api/v2/anomalie-adresse" \
  -H "Content-Type: application/json" \
  -d '{
    "anomalie_type": "AnomalieAdresse.creation",
    "description": "Adresse manquante dans le référentiel",
    "code_oi": "OIAA",
    "code_oc": "OCBB",
    "code_postal": "75001",
    "commune": "Paris"
  }'
```

**Lister les anomalies :**

```bash
curl "http://127.0.0.1:8000/api/v2/anomalie-adresse?limit=10&offset=0"
```

**Récupérer une anomalie :**

```bash
curl "http://127.0.0.1:8000/api/v2/anomalie-adresse/1"
```

**Annuler une anomalie :**

```bash
curl -X PATCH "http://127.0.0.1:8000/api/v2/anomalie-adresse/1" \
  -H "Content-Type: application/json" \
  -d '{"status": "canceled"}'
```

## Tests

```bash
# Exécuter les tests avec couverture
pytest --cov=app --cov-report=term-missing --cov-fail-under=80

# Ou avec Make
make test
```

Couverture actuelle : **97%** (minimum requis : 80%)

## Linting

```bash
# Vérifier le code
ruff check app tests

# Corriger automatiquement
ruff check --fix app tests

# Formater le code
ruff format app tests

# Ou avec Make
make lint
make format
```

## Structure du projet

```
anomalie-adresse-api/
├── app/
│   ├── __init__.py
│   ├── main.py           # Application FastAPI
│   ├── config.py         # Configuration (Pydantic Settings)
│   ├── database.py       # Connexion base de données
│   ├── models.py         # Modèles SQLAlchemy
│   ├── schemas.py        # Schémas Pydantic
│   ├── crud.py           # Opérations CRUD
│   └── routers/
│       ├── __init__.py
│       └── anomalies.py  # Endpoints anomalie-adresse
├── tests/
│   ├── __init__.py
│   ├── conftest.py       # Fixtures pytest
│   └── test_anomalies.py # Tests API
├── docs/
│   └── jira_tickets.md   # Tickets techniques (Partie 2)
├── pyproject.toml        # Configuration projet
├── Makefile              # Commandes utilitaires
├── Dockerfile            # Configuration Docker
└── README.md
```

## Stack technique

| Composant | Version | Justification |
|-----------|---------|---------------|
| Python | 3.10+ | Syntaxe moderne (`X \| Y` union types) |
| FastAPI | >= 0.115.0 | Framework async performant, documentation auto |
| SQLAlchemy | >= 2.0.0 | ORM moderne avec support type hints |
| Pydantic | >= 2.0.0 | Validation et sérialisation des données |
| SQLite | - | Base légère, suffisante pour le test |
| Ruff | >= 0.4.0 | Linter/formatter rapide (remplace flake8+black) |
| pytest | >= 8.0.0 | Framework de test avec couverture |

## Docker

```bash
# Build
docker build -t anomalie-adresse-api .

# Run
docker run -d -p 8000:8000 anomalie-adresse-api
```

## Codes d'erreur

| Code | Signification |
|------|---------------|
| 201 | Anomalie créée avec succès |
| 200 | Requête réussie |
| 400 | Requête invalide |
| 404 | Anomalie non trouvée |
| 409 | Transition d'état non autorisée |
| 422 | Erreur de validation |

## Licence

MIT
