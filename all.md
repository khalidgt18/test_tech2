# COMPLETE UNDERSTANDING OF THE TECHNICAL TEST

## Context
- **Role**: Opérateur d'Infrastructure (OI)
- **Objective**: Expose an API to Opérateurs Commerciaux (OC) for address anomaly management
- **Standard**: Interop Fibre specification (OAS 3.0)

---

## PART 1: API Implementation (Python/FastAPI)

### Functional Rules (Simplified)
- When OC submits anomaly via API → status = `ACKNOWLEDGED`
- Only transition allowed: `ACKNOWLEDGED` → `CANCELED` (via API route)
- Must follow Interop Swagger structures/endpoints

### Endpoints to Implement

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/anomalie-adresse` | Create anomaly (returns ACKNOWLEDGED) |
| `GET` | `/anomalie-adresse/{AnomalieAdresseId}` | Get anomaly + status |
| `PATCH` | `/anomalie-adresse/{AnomalieAdresseId}` | Cancel anomaly (ACKNOWLEDGED→CANCELED) |

### API Configuration
- Base path: `/api/v2`
- Port: 8080
- Pagination: `limit=50` (default), `offset=0`, max `limit=100`

### Schemas Identified
- `AnomalieAdresseBase`, `AnomalieAdresseCreation`, `AnomalieAdresseUpdate`
- `Building`, `Note`, `Attachment`, `Event`
- `TroubleTicket` (parent), `RelatedBuilding`, `RelatedAnomalie`

### Technical Constraints
- Python + FastAPI
- Data model: in-memory or database (free choice)
- Unit tests with coverage >= 80%
- README mandatory

### Error Handling
- 400: Invalid request
- 409: Invalid state transition

---

## PART 2: Jira Technical Tickets

### Full Workflow to Document
```
OC → ACKNOWLEDGED → IN_PROGRESS → RESOLVED → CLOSED (+ CANCELED)
```

### Workflow Transitions (from screenshots)
- Yellow arrows = OC transitions
- Blue arrows = OI transitions
- Attachments: PENDING → VALIDATED/REJECTED (virus scan, content-type check)

### System Integration Requirements
- ITSM integration (triggers state changes)
- Kafka messaging (notifies state changes)
- Workflow engine
- Observability
- Complete test coverage

### Architecture (from dependency diagram)
- API Proxy → Attachment API → S3
- API Proxy → Trouble Ticket API → DB

---

## DOCX Context (Planning Transmission)

The DOCX describes OC-to-OI intervention planning transmission (related but separate process):

### File Formats
- XLSX/CSV

### Transmission Schedule
- 3x/week (Sun-Mon, Tue-Wed, Thu-Fri, 0h-5h)

### Transmission Methods
- Email (transitoire) - ZIP with password for RGPD compliance
- Secure FTP (cible)

### File Naming
- Mail: `CodeOC_Planning_V10_aaaammjj.xlsx`
- FTP: `CodeOI_CodeOC_Planning_V10_aaaammjj_numsequence.csv`

### Key Fields
| Champ | Format | RACC | SAV | Description |
|-------|--------|------|-----|-------------|
| ReferenceCommandePriseInterneOC | Alphanum, 30 chars max | O | F | Référence commande propre à l'OC |
| ReferencePrestationPrise | Alphanum, 30 chars max | O | F | Référence commerciale du service d'accès propre à l'OI |
| ReferencePrise | Alphanum, 30 chars max | O | O | Référence PTO unique (format ARCEP) |
| IdentifiantImmeuble | Alphanum, 30 chars max | O | | |
| CodePostalImmeuble | Alphanum, 5 chars | O | | |
| CommuneImmeuble | Alphanum, 30 chars max | O | | |
| NumeroVoieImmeuble | Numérique, 10 chars max | O | | |
| ComplementNumeroVoieImmeuble | Alphanum, 1 char | O | | |
| TypeVoieImmeuble | Alphanum, 20 chars max | O | | |
| LibelleVoieImmeuble | Alphanum, 50 chars max | O | | |
| Batiment | Alphanum, 60 chars max | C | C | Conditionné à logement collectif |
| Escalier | Alphanum, 25 chars max | C | C | Conditionné à logement collectif |
| Etage | Alphanum, 25 chars max | C | C | Conditionné à logement collectif |
| DateFlux | DateTime AAAAMMJJ HH:MM | O | O | Date d'envoi du fichier |
| TypeRDV | Alphanum, 32 chars max | O | O | RACC/SAV |
| RANG_1_OC | Alphanum, 50 chars max | O | O | Nom société Rang 1 de l'OC signataire PPR |
| DateRDV | DateTime AAAAMMJJ | O | | |
| HeureDebutRDV | HH:MM | O | | |
| DureeRDV | Alphanum | F | F | |
| DomaineCommande | Alphanum, 4 chars | | | |
| CodeOC | Alphanum, 4 chars | C | C | Champ réservé à l'envoi par mail |
| CodeOI | Alphanum, 4 chars | C | C | Champ réservé à l'envoi par mail |

Legend: O = Obligatoire, F = Facultatif, C = Conditionnel

---

## API Endpoints Summary (from Swagger Screenshots)

### TroubleTicket Management
- `GET /anomalie-adresse` - Get all trouble tickets
- `HEAD /anomalie-adresse` - Count trouble tickets
- `POST /anomalie-adresse` - Create a trouble ticket
- `GET /anomalie-adresse/{AnomalieAdresseId}` - Get a trouble ticket
- `PUT /anomalie-adresse/{AnomalieAdresseId}` - Update a trouble ticket
- `PATCH /anomalie-adresse/{AnomalieAdresseId}` - Partially update a trouble ticket

### Note Management
- `GET /anomalie-adresse/{AnomalieAdresseId}/note` - Get all notes
- `HEAD /anomalie-adresse/{AnomalieAdresseId}/note` - Count notes
- `POST /anomalie-adresse/{AnomalieAdresseId}/note` - Create a note

### Attachment Management
- `GET /anomalie-adresse/{AnomalieAdresseId}/attachment` - Get all attachments
- `HEAD /anomalie-adresse/{AnomalieAdresseId}/attachment` - Count attachments
- `POST /anomalie-adresse/{AnomalieAdresseId}/attachment` - Create attachment
- `GET /anomalie-adresse/{AnomalieAdresseId}/attachment/{AttachmentId}/content` - Download attachment

### Event Management
- `GET /anomalie-adresse/event` - Get all events
- `HEAD /anomalie-adresse/event` - Count events
- `POST /anomalie-adresse/event` - Receive event for trouble ticket

### OC Endpoints
- `POST /anomalie-adresse/event` - Receive an event for a trouble ticket

---

## Schemas List (from Swagger)

### AnomalieAdresse Schemas
- AnomalieAdresseBase
- AnomalieAdresseCreation
- AnomalieAdresseCreationBuilding
- AnomalieAdresseNewBuilding
- AnomalieAdresseNewBuildingBuilding
- AnomalieAdresseUpdate
- AnomalieAdresseUpdateImb
- AnomalieAdresseUpdateImbIssues
- AnomalieAdresseUpdateNbLogements
- AnomalieAdresseUpdateNbLogementsIssues

### UpdateImbIssues Building Schemas
- UpdateImbIssuesBuildingGeographicLocations
- UpdateImbIssuesBuildingName
- UpdateImbIssuesBuildingCity
- UpdateImbIssuesBuildingPostcode
- UpdateImbIssuesBuildingStreetName
- UpdateImbIssuesBuildingStreetNr
- UpdateImbIssuesBuildingStreetNrSuffix
- UpdateImbIssuesBuildingStreetType
- UpdateImbIssuesBuildingCodeInsee
- UpdateImbIssuesBuildingCodeHexacle
- UpdateImbIssuesBuildingCodeHexacleVoie
- UpdateImbIssuesBuildingCodeRivoli
- UpdateImbIssuesBuildingCodeBan
- UpdateImbIssuesBuildingPmId

### Core Schemas
- Building
- Note
- Attachment
- Event
- EventAnomalieAdresse
- EventAnomalieAdresseNote
- EventAnomalieAdresseAttachmentCreation
- EventAnomalieAdresseAttachmentUpdate
- RelatedBuilding
- RelatedAnomalie

---

## Types de Signalement (Anomaly Types)

```
TroubleTicket
    └── AnomalieAdresse
            ├── AnomalieAdresseUpdate
            │       ├── AnomalieAdresse.modification
            │       └── AnomalieAdresse.nbLogements
            └── AnomalieAdresseCreation
                    ├── AnomalieAdresse.creation
                    └── AnomalieAdresse.batiment
```

---

## Workflow State Machine

### Main Workflow States
```
                    ┌──────────────┐
                    │   REJECTED   │
                    └──────────────┘
                          ↑
    ┌─────────────────────┼─────────────────────┐
    │                     │                     │
    ▼                     │                     │
┌──────────────┐    ┌─────┴──────┐    ┌──────────────┐
│ ACKNOWLEDGED │───►│  CANCELED  │    │ IN_PROGRESS  │
└──────────────┘    └────────────┘    └──────────────┘
    │                                       │
    │                                       ▼
    │                               ┌──────────────┐
    │                               │   PENDING    │
    │                               └──────────────┘
    │                                       │
    │                                       ▼
    │                               ┌──────────────┐
    │                               │   RESOLVED   │
    │                               └──────────────┘
    │                                       │
    │                                       ▼
    └──────────────────────────────►┌──────────────┐
                                    │    CLOSED    │
                                    └──────────────┘
```

### Transition Actors
- **Yellow arrows** = OC (Opérateur Commercial) transitions
- **Blue arrows** = OI (Opérateur d'Infrastructure) transitions

### Attachment Sub-Workflow
```
    multipart (file + json)
           │
           ▼
    ┌──────────────┐
    │   PENDING    │  ← Attente validation: sha, scan antivirus, content-type
    └──────────────┘
           │
     ┌─────┴─────┐
     ▼           ▼
┌─────────┐ ┌──────────┐
│VALIDATED│ │ REJECTED │ ← si fichier corrompu, virus détecté, content-type error
└─────────┘ └──────────┘
```
