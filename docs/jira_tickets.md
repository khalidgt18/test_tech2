# Tickets Techniques - Workflow Complet Anomalie Adresse

## Contexte

Ce document contient les tickets techniques pour l'implémentation du workflow complet de gestion des anomalies d'adresse côté OI (Opérateur d'Infrastructure).

### Workflow cible

```
OC → ACKNOWLEDGED → IN_PROGRESS → RESOLVED → CLOSED (+ CANCELED)
```

### Architecture cible

```
┌─────────────────────────────────────────────────────────────────┐
│                          API Gateway                             │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Anomalie Adresse API                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │   Routes    │──│   Services  │──│   Workflow Engine       │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
         │                  │                      │
         ▼                  ▼                      ▼
┌─────────────┐    ┌─────────────┐        ┌─────────────┐
│  Database   │    │    ITSM     │        │    Kafka    │
│  (PostgreSQL)│    │  Connector  │        │   Broker    │
└─────────────┘    └─────────────┘        └─────────────┘
```

---

## Epic: ANOM-001 - Implémentation du Workflow Complet

**Description** : Implémenter le workflow complet de gestion des anomalies d'adresse avec intégration ITSM et Kafka.

**Objectif** : Permettre le cycle de vie complet d'une anomalie depuis sa création par l'OC jusqu'à sa clôture.

---

## Story: ANOM-100 - Moteur de Workflow

### ANOM-101 - Définition du moteur de workflow

**Type** : Story
**Priorité** : High
**Estimation** : 5 points

**Description** :
Implémenter un moteur de workflow pour gérer les transitions d'état des anomalies.

**Critères d'acceptation** :
- [ ] Le moteur valide les transitions autorisées selon la matrice suivante :

| État actuel | Transitions autorisées | Acteur |
|------------|------------------------|--------|
| ACKNOWLEDGED | IN_PROGRESS, CANCELED | OI, OC |
| IN_PROGRESS | RESOLVED, CANCELED | OI |
| RESOLVED | CLOSED, IN_PROGRESS | OI, OC |
| CLOSED | - (état final) | - |
| CANCELED | - (état final) | - |

- [ ] Les transitions non autorisées retournent une erreur 409
- [ ] Chaque transition est loggée avec timestamp et acteur
- [ ] Les événements de transition sont publiés sur Kafka

**Tâches techniques** :
- Créer `app/workflow/engine.py` avec la classe `WorkflowEngine`
- Définir la matrice de transitions dans `app/workflow/transitions.py`
- Ajouter les validations dans le service d'anomalie
- Tests unitaires pour toutes les transitions valides/invalides

**Dépendances** : Aucune

---

### ANOM-102 - Implémentation des nouveaux endpoints de transition

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Ajouter les endpoints API pour les nouvelles transitions d'état.

**Critères d'acceptation** :
- [ ] `PATCH /api/v2/anomalie-adresse/{id}/start` : ACKNOWLEDGED → IN_PROGRESS
- [ ] `PATCH /api/v2/anomalie-adresse/{id}/resolve` : IN_PROGRESS → RESOLVED
- [ ] `PATCH /api/v2/anomalie-adresse/{id}/close` : RESOLVED → CLOSED
- [ ] `PATCH /api/v2/anomalie-adresse/{id}/reopen` : RESOLVED → IN_PROGRESS
- [ ] Chaque endpoint retourne l'anomalie mise à jour
- [ ] Documentation Swagger mise à jour

**Tâches techniques** :
- Modifier `app/routers/anomalies.py`
- Ajouter les schémas de réponse pour chaque transition
- Tests d'intégration pour chaque endpoint
- Mettre à jour la documentation OpenAPI

**Dépendances** : ANOM-101

---

## Story: ANOM-200 - Intégration ITSM

### ANOM-201 - Connecteur ITSM générique

**Type** : Story
**Priorité** : High
**Estimation** : 5 points

**Description** :
Créer un connecteur abstrait pour l'intégration avec les systèmes ITSM (ServiceNow, Jira Service Management, etc.).

**Critères d'acceptation** :
- [ ] Interface abstraite `ITSMConnector` avec les méthodes :
  - `create_ticket(anomalie) -> str` (retourne l'ID ITSM)
  - `update_ticket(itsm_id, status, comment)`
  - `get_ticket_status(itsm_id) -> str`
  - `close_ticket(itsm_id, resolution)`
- [ ] Implémentation mock pour les tests
- [ ] Configuration via variables d'environnement
- [ ] Gestion des erreurs et retry avec backoff exponentiel

**Tâches techniques** :
- Créer `app/integrations/itsm/base.py` avec l'interface
- Créer `app/integrations/itsm/mock.py` pour les tests
- Ajouter les configurations dans `app/config.py`
- Tests unitaires avec mocks

**Dépendances** : Aucune

---

### ANOM-202 - Implémentation connecteur ServiceNow

**Type** : Story
**Priorité** : Medium
**Estimation** : 5 points

**Description** :
Implémenter le connecteur ITSM pour ServiceNow.

**Critères d'acceptation** :
- [ ] Authentification OAuth2 avec ServiceNow
- [ ] Mapping des champs anomalie vers incident ServiceNow
- [ ] Synchronisation bidirectionnelle des statuts
- [ ] Gestion des pièces jointes
- [ ] Logs détaillés des appels API

**Tâches techniques** :
- Créer `app/integrations/itsm/servicenow.py`
- Configurer les credentials via secrets/vault
- Tests d'intégration avec instance ServiceNow de test
- Documentation du mapping des champs

**Dépendances** : ANOM-201

---

### ANOM-203 - Synchronisation ITSM → Anomalie

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Implémenter la réception des mises à jour de statut depuis l'ITSM.

**Critères d'acceptation** :
- [ ] Webhook endpoint pour recevoir les notifications ITSM
- [ ] Validation de la signature des webhooks
- [ ] Mapping des statuts ITSM vers statuts Interop
- [ ] Mise à jour de l'anomalie et publication Kafka

**Tâches techniques** :
- Créer `app/routers/webhooks.py`
- Implémenter la validation HMAC des webhooks
- Mapper les statuts ITSM → Interop
- Tests avec payloads réels

**Dépendances** : ANOM-201, ANOM-301

---

## Story: ANOM-300 - Intégration Kafka

### ANOM-301 - Configuration producteur Kafka

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Configurer et implémenter le producteur Kafka pour les événements d'anomalie.

**Critères d'acceptation** :
- [ ] Connexion au cluster Kafka avec SSL/SASL
- [ ] Topic : `anomalie-adresse-events`
- [ ] Schéma Avro pour les événements
- [ ] Garantie de livraison "at least once"
- [ ] Métriques de publication (succès, erreurs, latence)

**Tâches techniques** :
- Ajouter `aiokafka` aux dépendances
- Créer `app/messaging/kafka/producer.py`
- Définir le schéma Avro dans `app/messaging/schemas/`
- Configuration dans `app/config.py`
- Tests avec Kafka embarqué (testcontainers)

**Dépendances** : Aucune

---

### ANOM-302 - Définition des événements Kafka

**Type** : Story
**Priorité** : High
**Estimation** : 2 points

**Description** :
Définir la structure des événements publiés sur Kafka.

**Critères d'acceptation** :
- [ ] Événement `AnomalieCreated`
- [ ] Événement `AnomalieStatusChanged`
- [ ] Événement `AnomalieCanceled`
- [ ] Événement `AnomalieClosed`
- [ ] Tous les événements incluent : timestamp, anomalie_id, actor, previous_status, new_status

**Structure événement** :
```json
{
  "event_type": "AnomalieStatusChanged",
  "event_id": "uuid",
  "timestamp": "2024-01-15T10:30:00Z",
  "anomalie_id": 123,
  "code_oi": "OIAA",
  "code_oc": "OCBB",
  "previous_status": "acknowledged",
  "new_status": "inProgress",
  "actor": "ITSM",
  "metadata": {}
}
```

**Tâches techniques** :
- Créer `app/messaging/events.py` avec les classes d'événements
- Définir les schémas Avro
- Documentation des événements

**Dépendances** : Aucune

---

### ANOM-303 - Publication des événements de transition

**Type** : Story
**Priorité** : High
**Estimation** : 2 points

**Description** :
Publier automatiquement les événements Kafka lors des transitions d'état.

**Critères d'acceptation** :
- [ ] Chaque transition publie un événement
- [ ] Publication asynchrone (non bloquante)
- [ ] Gestion des erreurs avec DLQ (Dead Letter Queue)
- [ ] Idempotence via event_id unique

**Tâches techniques** :
- Intégrer le producteur dans le workflow engine
- Configurer la DLQ
- Tests d'intégration

**Dépendances** : ANOM-301, ANOM-302, ANOM-101

---

### ANOM-304 - Consommateur Kafka pour notifications OC

**Type** : Story
**Priorité** : Medium
**Estimation** : 3 points

**Description** :
Implémenter un consommateur pour notifier les OC des changements de statut.

**Critères d'acceptation** :
- [ ] Consommation du topic `anomalie-adresse-events`
- [ ] Filtrage par code_oc
- [ ] Callback webhook vers l'OC (endpoint configurable)
- [ ] Retry en cas d'échec de notification

**Tâches techniques** :
- Créer `app/messaging/kafka/consumer.py`
- Service de notification OC
- Configuration des endpoints OC par code
- Tests d'intégration

**Dépendances** : ANOM-302

---

## Story: ANOM-400 - Observabilité

### ANOM-401 - Métriques Prometheus

**Type** : Story
**Priorité** : Medium
**Estimation** : 3 points

**Description** :
Exposer les métriques de l'application au format Prometheus.

**Critères d'acceptation** :
- [ ] Endpoint `/metrics` exposant les métriques
- [ ] Métriques métier :
  - `anomalies_total` (counter par status)
  - `anomalies_transitions_total` (counter par transition)
  - `anomalies_processing_duration_seconds` (histogram)
- [ ] Métriques techniques :
  - Latence des requêtes HTTP
  - Erreurs par endpoint
  - Connexions DB actives

**Tâches techniques** :
- Ajouter `prometheus-fastapi-instrumentator`
- Créer les métriques custom
- Dashboard Grafana de base
- Documentation des métriques

**Dépendances** : Aucune

---

### ANOM-402 - Structured Logging

**Type** : Story
**Priorité** : Medium
**Estimation** : 2 points

**Description** :
Implémenter le logging structuré en JSON pour faciliter l'analyse.

**Critères d'acceptation** :
- [ ] Format JSON pour tous les logs
- [ ] Champs standards : timestamp, level, message, request_id, anomalie_id
- [ ] Correlation ID propagé entre services
- [ ] Niveaux de log configurables par module

**Tâches techniques** :
- Configurer `structlog` ou `python-json-logger`
- Middleware pour injection du request_id
- Configuration par environnement
- Documentation du format de log

**Dépendances** : Aucune

---

### ANOM-403 - Health Checks avancés

**Type** : Story
**Priorité** : Medium
**Estimation** : 2 points

**Description** :
Implémenter des health checks détaillés pour le monitoring.

**Critères d'acceptation** :
- [ ] `/health/live` : liveness probe (API up)
- [ ] `/health/ready` : readiness probe (DB + Kafka + ITSM)
- [ ] Détail du statut de chaque dépendance
- [ ] Timeout configurable pour chaque check

**Réponse type** :
```json
{
  "status": "healthy",
  "checks": {
    "database": {"status": "healthy", "latency_ms": 5},
    "kafka": {"status": "healthy", "latency_ms": 12},
    "itsm": {"status": "healthy", "latency_ms": 150}
  }
}
```

**Tâches techniques** :
- Créer `app/routers/health.py`
- Implémenter les checks pour chaque service
- Tests des scénarios de dégradation

**Dépendances** : ANOM-201, ANOM-301

---

## Story: ANOM-500 - Tests et Qualité

### ANOM-501 - Tests d'intégration complets

**Type** : Story
**Priorité** : High
**Estimation** : 5 points

**Description** :
Implémenter une suite complète de tests d'intégration.

**Critères d'acceptation** :
- [ ] Tests end-to-end du workflow complet
- [ ] Tests avec containers (PostgreSQL, Kafka, MockITSM)
- [ ] Tests de charge basiques (100 req/s)
- [ ] Couverture >= 85%

**Tâches techniques** :
- Configurer testcontainers
- Créer les fixtures pour l'environnement complet
- Scénarios de test E2E
- Pipeline CI avec tests d'intégration

**Dépendances** : ANOM-101, ANOM-201, ANOM-301

---

### ANOM-502 - Tests de contrat API

**Type** : Story
**Priorité** : Medium
**Estimation** : 3 points

**Description** :
Valider la conformité de l'API avec la spécification Interop.

**Critères d'acceptation** :
- [ ] Validation du schéma OpenAPI contre le swagger Interop
- [ ] Tests de contrat avec Pact ou Schemathesis
- [ ] Validation automatique dans la CI

**Tâches techniques** :
- Intégrer Schemathesis
- Configurer les tests de conformité
- Ajouter au pipeline CI

**Dépendances** : Aucune

---

## Story: ANOM-600 - Migration Base de Données

### ANOM-601 - Migration vers PostgreSQL

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Migrer de SQLite vers PostgreSQL pour la production.

**Critères d'acceptation** :
- [ ] Schéma compatible PostgreSQL
- [ ] Scripts de migration Alembic
- [ ] Configuration via DATABASE_URL
- [ ] Tests avec PostgreSQL

**Tâches techniques** :
- Configurer Alembic
- Créer la migration initiale
- Adapter les types SQLAlchemy si nécessaire
- Tests d'intégration avec PostgreSQL

**Dépendances** : Aucune

---

### ANOM-602 - Index et optimisations

**Type** : Story
**Priorité** : Medium
**Estimation** : 2 points

**Description** :
Optimiser les performances de la base de données.

**Critères d'acceptation** :
- [ ] Index sur status, code_oi, code_oc, created_at
- [ ] Index composite pour les recherches fréquentes
- [ ] Analyse des requêtes lentes
- [ ] Documentation des index

**Tâches techniques** :
- Analyser les patterns de requêtes
- Créer les migrations pour les index
- Tests de performance

**Dépendances** : ANOM-601

---

## Récapitulatif et Priorisation

### Sprint 1 - Fondations (Semaine 1-2)

| Ticket | Points | Priorité |
|--------|--------|----------|
| ANOM-101 | 5 | High |
| ANOM-102 | 3 | High |
| ANOM-201 | 5 | High |
| ANOM-301 | 3 | High |
| ANOM-302 | 2 | High |
| **Total** | **18** | |

### Sprint 2 - Intégrations (Semaine 3-4)

| Ticket | Points | Priorité |
|--------|--------|----------|
| ANOM-202 | 5 | Medium |
| ANOM-203 | 3 | High |
| ANOM-303 | 2 | High |
| ANOM-304 | 3 | Medium |
| ANOM-601 | 3 | High |
| **Total** | **16** | |

### Sprint 3 - Qualité et Observabilité (Semaine 5-6)

| Ticket | Points | Priorité |
|--------|--------|----------|
| ANOM-401 | 3 | Medium |
| ANOM-402 | 2 | Medium |
| ANOM-403 | 2 | Medium |
| ANOM-501 | 5 | High |
| ANOM-502 | 3 | Medium |
| ANOM-602 | 2 | Medium |
| **Total** | **17** | |

---

## Risques identifiés

| Risque | Impact | Probabilité | Mitigation |
|--------|--------|-------------|------------|
| Latence ITSM élevée | High | Medium | Circuit breaker, async processing |
| Perte de messages Kafka | High | Low | Acks=all, replication factor 3 |
| Incompatibilité schéma Interop | Medium | Medium | Tests de contrat, validation CI |
| Charge élevée | Medium | Medium | Auto-scaling, rate limiting |

---

## Définition of Done

Un ticket est considéré "Done" lorsque :

- [ ] Code implémenté et reviewé
- [ ] Tests unitaires passants (coverage >= 80%)
- [ ] Tests d'intégration passants
- [ ] Documentation mise à jour
- [ ] Déployé en environnement de staging
- [ ] Validé par le PO
