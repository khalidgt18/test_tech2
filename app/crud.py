from sqlalchemy.orm import Session

from app.models import AnomalieAdresse, AnomalieStatus
from app.schemas import AnomalieAdresseCreate


def create_anomalie(db: Session, anomalie: AnomalieAdresseCreate) -> AnomalieAdresse:
    """
    Create a new address anomaly with ACKNOWLEDGED status.

    Args:
        db: Database session
        anomalie: Anomaly creation data

    Returns:
        Created anomaly with ACKNOWLEDGED status
    """
    db_anomalie = AnomalieAdresse(
        external_id=anomalie.external_id,
        anomalie_type=anomalie.anomalie_type,
        status=AnomalieStatus.ACKNOWLEDGED,
        description=anomalie.description,
        code_oi=anomalie.code_oi,
        code_oc=anomalie.code_oc,
        reference_immeuble=anomalie.reference_immeuble,
        code_postal=anomalie.code_postal,
        commune=anomalie.commune,
        voie=anomalie.voie,
        numero_voie=anomalie.numero_voie,
    )
    db.add(db_anomalie)
    db.commit()
    db.refresh(db_anomalie)
    return db_anomalie


def get_anomalie(db: Session, anomalie_id: int) -> AnomalieAdresse | None:
    """
    Get an anomaly by its ID.

    Args:
        db: Database session
        anomalie_id: Anomaly ID

    Returns:
        Anomaly if found, None otherwise
    """
    return db.query(AnomalieAdresse).filter(AnomalieAdresse.id == anomalie_id).first()


def get_anomalies(
    db: Session, skip: int = 0, limit: int = 50
) -> list[AnomalieAdresse]:
    """
    Get a list of anomalies with pagination.

    Args:
        db: Database session
        skip: Number of records to skip (offset)
        limit: Maximum number of records to return

    Returns:
        List of anomalies
    """
    return db.query(AnomalieAdresse).offset(skip).limit(limit).all()


def cancel_anomalie(db: Session, anomalie: AnomalieAdresse) -> AnomalieAdresse:
    """
    Cancel an anomaly (transition to CANCELED status).

    Args:
        db: Database session
        anomalie: Anomaly to cancel

    Returns:
        Updated anomaly with CANCELED status
    """
    anomalie.status = AnomalieStatus.CANCELED
    db.commit()
    db.refresh(anomalie)
    return anomalie
