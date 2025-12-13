from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.models import AnomalieStatus
from app.schemas import (
    AnomalieAdresseCreate,
    AnomalieAdresseResponse,
    AnomalieAdresseUpdate,
    ErrorResponse,
)

router = APIRouter(
    prefix="/anomalie-adresse",
    tags=["TroubleTicket"],
)


@router.post(
    "",
    response_model=AnomalieAdresseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a trouble ticket",
    description="Create a new address anomaly. The anomaly is created with ACKNOWLEDGED status.",
    responses={
        201: {"description": "Anomaly created successfully"},
        422: {"description": "Validation error", "model": ErrorResponse},
    },
)
def create_anomalie(
    anomalie: AnomalieAdresseCreate,
    db: Annotated[Session, Depends(get_db)],
) -> AnomalieAdresseResponse:
    """
    Create a new address anomaly (TroubleTicket).

    When an OC submits an anomaly via this endpoint, it is immediately
    created with the status ACKNOWLEDGED.
    """
    db_anomalie = crud.create_anomalie(db=db, anomalie=anomalie)
    return AnomalieAdresseResponse.model_validate(db_anomalie)


@router.get(
    "",
    response_model=list[AnomalieAdresseResponse],
    summary="Get all trouble tickets",
    description="Retrieve a paginated list of address anomalies.",
    responses={
        200: {"description": "List of anomalies"},
    },
)
def list_anomalies(
    db: Annotated[Session, Depends(get_db)],
    offset: Annotated[int, Query(ge=0, description="Number of records to skip")] = 0,
    limit: Annotated[
        int, Query(ge=1, le=100, description="Maximum number of records")
    ] = 50,
) -> list[AnomalieAdresseResponse]:
    """
    Get all address anomalies with pagination.

    Default pagination: limit=50, offset=0. Maximum limit is 100.
    """
    anomalies = crud.get_anomalies(db=db, skip=offset, limit=limit)
    return [AnomalieAdresseResponse.model_validate(a) for a in anomalies]


@router.get(
    "/{anomalie_adresse_id}",
    response_model=AnomalieAdresseResponse,
    summary="Get a trouble ticket",
    description="Retrieve a specific address anomaly by its ID.",
    responses={
        200: {"description": "Anomaly details"},
        404: {"description": "Anomaly not found", "model": ErrorResponse},
    },
)
def get_anomalie(
    anomalie_adresse_id: Annotated[int, Path(description="Anomaly ID", ge=1)],
    db: Annotated[Session, Depends(get_db)],
) -> AnomalieAdresseResponse:
    """
    Get a specific address anomaly by ID.

    Returns the anomaly with its current status.
    """
    db_anomalie = crud.get_anomalie(db=db, anomalie_id=anomalie_adresse_id)
    if db_anomalie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "NOT_FOUND",
                "reason": "Resource not found",
                "message": f"Anomalie with id {anomalie_adresse_id} not found",
                "status": 404,
            },
        )
    return AnomalieAdresseResponse.model_validate(db_anomalie)


@router.patch(
    "/{anomalie_adresse_id}",
    response_model=AnomalieAdresseResponse,
    summary="Partially update a trouble ticket",
    description="Update the status of an address anomaly. Used primarily for cancellation.",
    responses={
        200: {"description": "Anomaly updated successfully"},
        400: {"description": "Invalid request", "model": ErrorResponse},
        404: {"description": "Anomaly not found", "model": ErrorResponse},
        409: {"description": "Invalid state transition", "model": ErrorResponse},
    },
)
def update_anomalie_status(
    anomalie_adresse_id: Annotated[int, Path(description="Anomaly ID", ge=1)],
    update_data: AnomalieAdresseUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> AnomalieAdresseResponse:
    """
    Update an anomaly's status (cancellation).

    The only allowed transition in this simplified implementation:
    - ACKNOWLEDGED -> CANCELED

    Returns an error if:
    - The anomaly does not exist (404)
    - The transition is not valid (409)
    """
    db_anomalie = crud.get_anomalie(db=db, anomalie_id=anomalie_adresse_id)

    if db_anomalie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "NOT_FOUND",
                "reason": "Resource not found",
                "message": f"Anomalie with id {anomalie_adresse_id} not found",
                "status": 404,
            },
        )

    # Validate state transition: only ACKNOWLEDGED -> CANCELED is allowed
    if update_data.status == AnomalieStatus.CANCELED:
        if db_anomalie.status != AnomalieStatus.ACKNOWLEDGED:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "INVALID_STATE_TRANSITION",
                    "reason": "State transition not allowed",
                    "message": f"Cannot cancel anomaly in status '{db_anomalie.status.value}'. "
                    f"Only anomalies in 'acknowledged' status can be canceled.",
                    "status": 409,
                },
            )
        db_anomalie = crud.cancel_anomalie(db=db, anomalie=db_anomalie)
    else:
        # For this simplified test, only cancellation is implemented
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "INVALID_REQUEST",
                "reason": "Invalid status update",
                "message": f"Status transition to '{update_data.status.value}' is not supported "
                f"in this simplified implementation. Only 'canceled' is allowed.",
                "status": 400,
            },
        )

    return AnomalieAdresseResponse.model_validate(db_anomalie)
