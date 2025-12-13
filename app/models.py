from datetime import UTC, datetime
from enum import Enum

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utc_now() -> datetime:
    """Return current UTC datetime."""
    return datetime.now(UTC)


class AnomalieStatus(str, Enum):
    """Status values for anomalie d'adresse following Interop specification."""

    ACKNOWLEDGED = "acknowledged"
    CANCELED = "canceled"
    IN_PROGRESS = "inProgress"
    PENDING = "pending"
    RESOLVED = "resolved"
    CLOSED = "closed"
    REJECTED = "rejected"


class AnomalieType(str, Enum):
    """Types of address anomalies following Interop specification."""

    CREATION = "AnomalieAdresse.creation"
    MODIFICATION = "AnomalieAdresse.modification"
    NB_LOGEMENTS = "AnomalieAdresse.nbLogements"
    BATIMENT = "AnomalieAdresse.batiment"


class AnomalieAdresse(Base):
    """SQLAlchemy model for address anomaly (TroubleTicket)."""

    __tablename__ = "anomalie_adresse"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # External reference from OC
    external_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Anomaly type
    anomalie_type: Mapped[AnomalieType] = mapped_column(
        SQLEnum(AnomalieType), nullable=False
    )

    # Status following Interop workflow
    status: Mapped[AnomalieStatus] = mapped_column(
        SQLEnum(AnomalieStatus), default=AnomalieStatus.ACKNOWLEDGED, nullable=False
    )

    # Description of the anomaly
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Building identification (simplified for test)
    code_oi: Mapped[str] = mapped_column(String(4), nullable=False)
    code_oc: Mapped[str] = mapped_column(String(4), nullable=False)

    # Address fields (simplified)
    reference_immeuble: Mapped[str | None] = mapped_column(String(30), nullable=True)
    code_postal: Mapped[str | None] = mapped_column(String(5), nullable=True)
    commune: Mapped[str | None] = mapped_column(String(100), nullable=True)
    voie: Mapped[str | None] = mapped_column(String(200), nullable=True)
    numero_voie: Mapped[str | None] = mapped_column(String(10), nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )
