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

### ANOM-102 - Extension de l'endpoint PATCH pour le workflow complet

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Étendre l'endpoint PATCH existant pour supporter toutes les transitions du workflow complet, en conformité avec la spécification Interop.

**Note de conception** :
Le swagger Interop définit `PATCH /{id}` avec le statut dans le body de la requête.
Cette approche est préférée aux endpoints nommés (`/start`, `/resolve`) car :
- Conformité avec le contrat API Interop
- Plus RESTful (pas de verbe dans l'URL)
- Plus flexible pour les évolutions futures

**Critères d'acceptation** :
- [ ] `PATCH /api/v2/anomalie-adresse/{id}` accepte tous les statuts du workflow
- [ ] Le WorkflowEngine valide les transitions autorisées
- [ ] Transitions supportées via le body `{"status": "..."}` :
  - `acknowledged` → `inProgress`, `canceled`
  - `inProgress` → `resolved`, `canceled`
  - `resolved` → `closed`, `inProgress` (reopen)
- [ ] Retourne 409 Conflict si transition non autorisée
- [ ] Retourne 400 Bad Request si statut invalide
- [ ] Chaque transition retourne l'anomalie mise à jour
- [ ] Documentation Swagger mise à jour

**Structure de la requête** :
```json
PATCH /api/v2/anomalie-adresse/{id}
{
  "status": "inProgress",
  "statusChangeReason": "Prise en charge par l'équipe technique"
}
```

**Tâches techniques** :
- Modifier `app/routers/anomalies.py` pour intégrer le WorkflowEngine
- Étendre `AnomalieAdresseUpdate` schema avec `statusChangeReason` optionnel
- Ajouter les schémas de réponse pour chaque transition
- Tests d'intégration pour chaque transition valide/invalide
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
- Créer `app/integrations/itsm/base.py` avec l'interface abstraite
- Créer `app/integrations/itsm/mock.py` pour les tests
- Ajouter les configurations dans `app/config.py`
- Tests unitaires avec mocks

**Dépendances** : Aucune

---

### ANOM-204 - Circuit Breaker et Fallback ITSM

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Ajouter une couche de résilience (Circuit Breaker) au connecteur ITSM pour gérer les pannes et la latence.

**Critères d'acceptation - Circuit Breaker :**
- [ ] Circuit breaker wrapper avec seuils configurables :
  - `ITSM_FAILURE_THRESHOLD` : Nombre d'échecs consécutifs avant ouverture du circuit (défaut: 5)
  - `ITSM_SUCCESS_THRESHOLD` : Nombre de succès requis pour refermer le circuit (défaut: 2)
  - `ITSM_RECOVERY_TIMEOUT` : Durée en secondes avant passage en semi-ouvert (défaut: 30)
- [ ] États du circuit : FERMÉ (normal) → OUVERT (bloqué) → SEMI-OUVERT (test)
- [ ] Métriques exposées : état du circuit, nombre d'échecs, temps depuis dernière ouverture

**Critères d'acceptation - Fallback :**
- [ ] File d'attente locale (Redis ou table DB `itsm_pending_operations`) pour les opérations en échec
- [ ] Retry automatique via job asynchrone quand le circuit se ferme
- [ ] Notification/alerte (log + métrique) quand le circuit s'ouvre
- [ ] L'anomalie est marquée avec `itsm_sync_status: "pending"` en attendant la synchronisation
- [ ] Endpoint admin `GET /admin/itsm/status` pour voir l'état du circuit et la file d'attente

**Diagramme du Circuit Breaker :**
```
    ┌─────────┐  échecs >= seuil   ┌─────────┐
    │  FERMÉ  │───────────────────►│ OUVERT  │
    │(normal) │                    │(bloqué) │
    └────┬────┘                    └────┬────┘
         ▲                              │
         │ succès >= seuil              │ après timeout
         │                              ▼
    ┌────┴────┐                    ┌─────────┐
    │         │◄───────────────────│ SEMI-   │
    │         │    test réussi     │ OUVERT  │
    └─────────┘                    └─────────┘
```

**Configuration environnement :**
```env
ITSM_FAILURE_THRESHOLD=5
ITSM_SUCCESS_THRESHOLD=2
ITSM_RECOVERY_TIMEOUT=30
ITSM_RETRY_MAX_ATTEMPTS=3
ITSM_RETRY_BACKOFF_BASE=2.0
```

**Tâches techniques** :
- Créer `app/integrations/itsm/circuit_breaker.py` avec le wrapper résilient
- Créer `app/integrations/itsm/fallback_queue.py` pour la gestion de la file d'attente
- Ajouter les configurations circuit breaker dans `app/config.py`
- Tests unitaires (scénarios : ouverture, fermeture, fallback)

**Dépendances** : ANOM-201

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

### ANOM-305 - Consommateur Kafka pour événements ITSM

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Implémenter un consommateur Kafka pour recevoir les événements de changement de statut depuis l'ITSM. Selon la spécification, "L'ITSM envoie des messages Kafka pour notifier les changements d'état".

**Note de conception** :
Ce ticket complète ANOM-203 (webhooks ITSM). Les deux mécanismes peuvent coexister :
- **Webhooks** : Pour les ITSM qui supportent les callbacks HTTP
- **Kafka** : Pour les ITSM qui publient directement sur Kafka (architecture event-driven)

**Critères d'acceptation** :
- [ ] Consommation du topic `itsm-anomalie-events` (ou topic configurable)
- [ ] Désérialisation des événements ITSM (format à définir avec l'équipe ITSM)
- [ ] Mapping des statuts ITSM vers statuts Interop :
  - `ITSM_IN_WORK` → `inProgress`
  - `ITSM_RESOLVED` → `resolved`
  - `ITSM_CLOSED` → `closed`
- [ ] Déclenchement des transitions via le WorkflowEngine
- [ ] Publication de l'événement de transition sur `anomalie-adresse-events`
- [ ] Gestion des événements dupliqués (idempotence via event_id)
- [ ] Dead Letter Queue pour les événements non traitables

**Structure événement ITSM attendue :**
```json
{
  "event_id": "uuid",
  "itsm_ticket_id": "INC0012345",
  "anomalie_id": 123,
  "itsm_status": "ITSM_RESOLVED",
  "resolution_note": "Adresse corrigée dans le référentiel",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Tâches techniques** :
- Créer `app/messaging/kafka/itsm_consumer.py`
- Définir le mapping des statuts dans `app/integrations/itsm/status_mapping.py`
- Intégrer avec le WorkflowEngine pour les transitions
- Configurer le consumer group et les offsets
- Tests d'intégration avec Kafka embarqué

**Dépendances** : ANOM-301, ANOM-302, ANOM-101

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

## Story: ANOM-700 - Aspects Opérationnels

### ANOM-701 - Rate Limiting API

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Implémenter un système de rate limiting pour protéger l'API contre les abus et la surcharge.

**Justification** :
Le risque "Charge élevée" identifié nécessite une protection proactive. Sans rate limiting :
- Un OC défaillant peut saturer l'API
- Pas de garantie de service équitable entre OC
- Vulnérabilité aux attaques DDoS

**Critères d'acceptation** :
- [ ] Rate limiting par OC (identifié via `code_oc` ou API key)
- [ ] Limites configurables par endpoint :
  - `POST /anomalie-adresse` : 100 req/min par OC
  - `GET /anomalie-adresse` : 500 req/min par OC
  - `PATCH /anomalie-adresse/{id}` : 200 req/min par OC
- [ ] Algorithme : Token Bucket ou Sliding Window
- [ ] Headers de réponse standards :
  - `X-RateLimit-Limit` : Limite totale
  - `X-RateLimit-Remaining` : Requêtes restantes
  - `X-RateLimit-Reset` : Timestamp de reset
- [ ] Réponse 429 Too Many Requests avec `Retry-After` header
- [ ] Stockage distribué (Redis) pour environnement multi-instance
- [ ] Métriques : requêtes limitées par OC, taux de dépassement

**Configuration environnement :**
```env
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REDIS_URL=redis://localhost:6379/1
RATE_LIMIT_DEFAULT_LIMIT=100
RATE_LIMIT_DEFAULT_WINDOW=60
```

**Tâches techniques** :
- Ajouter `slowapi` ou `fastapi-limiter` aux dépendances
- Créer `app/middleware/rate_limit.py`
- Configurer Redis pour le stockage des compteurs
- Middleware d'injection des headers
- Tests de charge pour valider les limites

**Dépendances** : Aucune

---

### ANOM-702 - Couche d'Idempotence

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Implémenter une couche d'idempotence pour les opérations POST et PATCH, garantissant qu'une requête répétée produit le même résultat.

**Justification** :
Sans idempotence :
- Les retries réseau peuvent créer des doublons
- Les timeouts côté client peuvent mener à des états incohérents
- Pas de garantie de cohérence en cas de panne

**Critères d'acceptation** :
- [ ] Support de l'en-tête `Idempotency-Key` (UUID fourni par le client)
- [ ] Stockage des résultats d'opérations avec TTL (24h par défaut)
- [ ] Pour une même clé :
  - Première requête : exécution normale, stockage du résultat
  - Requêtes suivantes : retour du résultat stocké (même status code, même body)
- [ ] Vérification de cohérence : même clé + payload différent = 422 Unprocessable Entity
- [ ] Stockage : Redis ou table dédiée `idempotency_keys`
- [ ] Métriques : hits/miss du cache d'idempotence

**Structure de stockage :**
```json
{
  "idempotency_key": "uuid-from-client",
  "request_path": "/api/v2/anomalie-adresse",
  "request_hash": "sha256-of-body",
  "response_status": 201,
  "response_body": "{...}",
  "created_at": "2024-01-15T10:30:00Z",
  "expires_at": "2024-01-16T10:30:00Z"
}
```

**Tâches techniques** :
- Créer `app/middleware/idempotency.py`
- Créer table ou structure Redis pour le stockage
- Middleware de vérification avant traitement
- Middleware de stockage après traitement
- Tests unitaires et d'intégration

**Dépendances** : Aucune

---

### ANOM-703 - Piste d'Audit (Audit Trail)

**Type** : Story
**Priorité** : High
**Estimation** : 3 points

**Description** :
Implémenter une piste d'audit complète pour tracer toutes les actions sur les anomalies.

**Justification** :
Requis pour :
- Conformité et traçabilité réglementaire
- Débogage des problèmes de workflow
- Analyse forensique en cas d'incident
- Reporting et statistiques métier

**Critères d'acceptation** :
- [ ] Table `audit_log` immuable (append-only, pas de UPDATE/DELETE)
- [ ] Enregistrement automatique pour chaque action :
  - Création d'anomalie
  - Changement de statut
  - Modification de données
  - Synchronisation ITSM
- [ ] Champs requis :
  - `id` : UUID
  - `anomalie_id` : Référence à l'anomalie
  - `action` : Type d'action (CREATE, STATUS_CHANGE, UPDATE, ITSM_SYNC)
  - `actor` : Qui a fait l'action (code_oc, SYSTEM, ITSM)
  - `actor_type` : Type d'acteur (OC, OI, SYSTEM, ITSM)
  - `previous_value` : État avant (JSON)
  - `new_value` : État après (JSON)
  - `metadata` : Infos contextuelles (IP, request_id, etc.)
  - `timestamp` : Date/heure UTC
- [ ] Endpoint de consultation : `GET /admin/audit/{anomalie_id}`
- [ ] Rétention configurable (archivage après X jours)

**Structure de la table :**
```sql
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    anomalie_id INTEGER NOT NULL,
    action VARCHAR(50) NOT NULL,
    actor VARCHAR(100) NOT NULL,
    actor_type VARCHAR(20) NOT NULL,
    previous_value JSONB,
    new_value JSONB,
    metadata JSONB,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    -- Pas de FK pour permettre l'archivage indépendant
    -- Index pour les requêtes fréquentes
    CONSTRAINT audit_log_no_update CHECK (TRUE)
);

CREATE INDEX ix_audit_anomalie_id ON audit_log(anomalie_id);
CREATE INDEX ix_audit_timestamp ON audit_log(timestamp);
CREATE INDEX ix_audit_action ON audit_log(action);
```

**Tâches techniques** :
- Créer le modèle `AuditLog` dans `app/models.py`
- Créer `app/services/audit.py` avec le service d'audit
- Migration Alembic pour la table
- Intégrer l'audit dans le WorkflowEngine et les services
- Endpoint admin pour consultation
- Tests unitaires

**Dépendances** : ANOM-601

---

## Récapitulatif et Priorisation

### Sprint 1 - Fondations

| Ticket | Description | Points | Priorité |
|--------|-------------|--------|----------|
| ANOM-101 | Moteur de workflow | 5 | High |
| ANOM-102 | Extension endpoint PATCH | 3 | High |
| ANOM-201 | Connecteur ITSM générique | 5 | High |
| ANOM-301 | Producteur Kafka | 3 | High |
| ANOM-302 | Définition événements Kafka | 2 | High |
| **Total** | | **18** | |

### Sprint 2 - Intégrations

| Ticket | Description | Points | Priorité |
|--------|-------------|--------|----------|
| ANOM-204 | Circuit Breaker + Fallback ITSM | 3 | High |
| ANOM-202 | Connecteur ServiceNow | 5 | Medium |
| ANOM-203 | Sync ITSM → Anomalie (webhooks) | 3 | High |
| ANOM-305 | Consumer Kafka ITSM | 3 | High |
| ANOM-303 | Publication événements transition | 2 | High |
| ANOM-601 | Migration PostgreSQL | 3 | High |
| **Total** | | **19** | |

### Sprint 3 - Qualité et Observabilité

| Ticket | Description | Points | Priorité |
|--------|-------------|--------|----------|
| ANOM-401 | Métriques Prometheus | 3 | Medium |
| ANOM-402 | Structured Logging (structlog) | 2 | Medium |
| ANOM-403 | Health Checks avancés | 2 | Medium |
| ANOM-501 | Tests d'intégration complets | 5 | High |
| ANOM-502 | Tests de contrat API | 3 | Medium |
| ANOM-602 | Index et optimisations DB | 2 | Medium |
| **Total** | | **17** | |

### Sprint 4 - Aspects Opérationnels

| Ticket | Description | Points | Priorité |
|--------|-------------|--------|----------|
| ANOM-701 | Rate Limiting API | 3 | High |
| ANOM-702 | Couche d'Idempotence | 3 | High |
| ANOM-703 | Piste d'Audit | 3 | High |
| ANOM-304 | Consumer Kafka notifications OC | 3 | Medium |
| **Total** | | **12** | |

### Résumé Global

| Sprint | Focus | Points | Durée estimée |
|--------|-------|--------|---------------|
| Sprint 1 | Fondations | 18 | 2 semaines |
| Sprint 2 | Intégrations | 19 | 2 semaines |
| Sprint 3 | Qualité | 17 | 2 semaines |
| Sprint 4 | Opérationnel | 12 | 1-2 semaines |
| **Total** | | **66 points** | ~7-8 semaines |

---

## Risques identifiés

| Risque | Impact | Probabilité | Mitigation | Ticket |
|--------|--------|-------------|------------|--------|
| Latence ITSM élevée | High | Medium | Circuit breaker (ANOM-201), file d'attente fallback, async processing | ANOM-201 |
| Perte de messages Kafka | High | Low | Acks=all, replication factor 3, DLQ | ANOM-301, ANOM-303 |
| Incompatibilité schéma Interop | Medium | Medium | Tests de contrat Schemathesis, validation CI | ANOM-502 |
| Charge élevée / DDoS | High | Medium | Rate limiting par OC, auto-scaling | ANOM-701 |
| Doublons / Incohérence | Medium | Medium | Idempotence via Idempotency-Key | ANOM-702 |
| Traçabilité insuffisante | Medium | Low | Audit trail complet | ANOM-703 |
| ITSM indisponible | High | Low | Circuit breaker + fallback queue | ANOM-201 |

---

## Définition of Done

Un ticket est considéré "Done" lorsque :

- [ ] Code implémenté et reviewé
- [ ] Tests unitaires passants (coverage >= 80%)
- [ ] Tests d'intégration passants
- [ ] Documentation mise à jour
- [ ] Déployé en environnement de staging
- [ ] Validé par le PO
