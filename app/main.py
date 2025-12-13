from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.database import Base, engine
from app.routers import anomalies

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler for startup and shutdown."""
    # Startup: Create database tables
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown: Nothing to clean up for SQLite


app = FastAPI(
    title=settings.app_name,
    description="""
## API de gestion des anomalies d'adresse - Interop Fibre

Cette API permet aux Opérateurs Commerciaux (OC) de signaler des anomalies
d'adresse aux Opérateurs d'Infrastructure (OI) conformément à la spécification
Interop Fibre.

### Workflow simplifié

Dans cette implémentation simplifiée :
- Une anomalie créée reçoit immédiatement le statut `ACKNOWLEDGED`
- La seule transition autorisée est `ACKNOWLEDGED` → `CANCELED`

### Types d'anomalies

- `AnomalieAdresse.creation` : Demande de création d'adresse
- `AnomalieAdresse.modification` : Demande de modification d'adresse
- `AnomalieAdresse.nbLogements` : Anomalie sur le nombre de logements
- `AnomalieAdresse.batiment` : Anomalie sur les informations de bâtiment
""",
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Include routers with API v2 prefix as per Interop specification
app.include_router(anomalies.router, prefix="/api/v2")


@app.get("/", tags=["Health"])
def health_check() -> dict:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
    }
