from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import AnomalieStatus, AnomalieType


class BuildingBase(BaseModel):
    """Building address information following Interop specification."""

    reference_immeuble: str | None = Field(
        None, max_length=30, description="Identifiant immeuble"
    )
    code_postal: str | None = Field(None, max_length=5, description="Code postal")
    commune: str | None = Field(None, max_length=100, description="Commune")
    voie: str | None = Field(None, max_length=200, description="Libellé voie")
    numero_voie: str | None = Field(None, max_length=10, description="Numéro de voie")


class AnomalieAdresseCreate(BaseModel):
    """Schema for creating an address anomaly (POST request)."""

    anomalie_type: AnomalieType = Field(
        ..., description="Type d'anomalie d'adresse"
    )
    description: str = Field(
        ..., min_length=1, max_length=2000, description="Description de l'anomalie"
    )
    code_oi: str = Field(
        ..., min_length=4, max_length=4, description="Code Opérateur d'Infrastructure"
    )
    code_oc: str = Field(
        ..., min_length=4, max_length=4, description="Code Opérateur Commercial"
    )
    external_id: str | None = Field(
        None, max_length=100, description="Référence externe OC"
    )

    # Building address (optional, simplified for test)
    reference_immeuble: str | None = Field(None, max_length=30)
    code_postal: str | None = Field(None, max_length=5)
    commune: str | None = Field(None, max_length=100)
    voie: str | None = Field(None, max_length=200)
    numero_voie: str | None = Field(None, max_length=10)


class AnomalieAdresseUpdate(BaseModel):
    """Schema for updating an address anomaly (PATCH request for cancellation)."""

    status: AnomalieStatus = Field(..., description="Nouveau statut de l'anomalie")


class AnomalieAdresseResponse(BaseModel):
    """Schema for anomaly response following Interop specification."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Identifiant unique de l'anomalie")
    external_id: str | None = Field(None, description="Référence externe OC")
    anomalie_type: AnomalieType = Field(..., description="Type d'anomalie")
    status: AnomalieStatus = Field(..., description="Statut actuel")
    description: str = Field(..., description="Description de l'anomalie")
    code_oi: str = Field(..., description="Code OI")
    code_oc: str = Field(..., description="Code OC")
    reference_immeuble: str | None = Field(None, description="Identifiant immeuble")
    code_postal: str | None = Field(None, description="Code postal")
    commune: str | None = Field(None, description="Commune")
    voie: str | None = Field(None, description="Libellé voie")
    numero_voie: str | None = Field(None, description="Numéro de voie")
    created_at: datetime = Field(..., description="Date de création")
    updated_at: datetime = Field(..., description="Date de dernière mise à jour")


class ErrorResponse(BaseModel):
    """Schema for error responses."""

    code: str = Field(..., description="Code d'erreur")
    reason: str = Field(..., description="Raison de l'erreur")
    message: str = Field(..., description="Message détaillé")
    status: int = Field(..., description="Code HTTP")
