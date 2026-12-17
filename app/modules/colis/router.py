from fastapi import (
    APIRouter,
    Query,
    UploadFile,
    File,
    status
)

from typing import Annotated

from app.shared.pagination import PaginatedResponse
from app.modules.colis.schemas import ColisFilters

from app.core.dependencies import DBSession

from app.modules.colis.service import ColisService

from app.modules.colis.schemas import (
    ColisCreate,
    ColisUpdate,
    ColisResponse,
    ColisAssignLivreur,
    ColisStatusUpdate,
    ProofUploadResponse
)

from app.modules.historique_livraison.schemas import (
    HistoriqueLivraisonResponse
)


router = APIRouter(
    prefix="/colis",
    tags=["Colis"]
)


# =========================================
# Create parcel
# =========================================

@router.post(
    "",
    response_model=ColisResponse,
    status_code=status.HTTP_201_CREATED
)
def create_colis(data: ColisCreate, db: DBSession):

    return ColisService(db).create(data)


# =========================================
# List parcels
# =========================================

@router.get(
    "",
    response_model=PaginatedResponse[ColisResponse]
)
def get_colis_list(
    db: DBSession,
    params: Annotated[ColisFilters, Query()]
):

    return ColisService(db).get_paginated(params)

# =========================================
# Track parcel
# =========================================

@router.get(
    "/tracking/{numero_suivi}",
    response_model=ColisResponse
)
def track_colis(numero_suivi: str, db: DBSession):

    return ColisService(db).get_by_tracking(numero_suivi)


# =========================================
# Upload proof
# =========================================

@router.post(
    "/proofs",
    response_model=ProofUploadResponse,
    status_code=status.HTTP_201_CREATED
)
def upload_proof(
    db: DBSession,
    file: UploadFile = File(...)
):

    return ColisService(db).upload_proof(
        file.file,
        file.content_type or ""
    )


# =========================================
# Get parcel by ID
# =========================================

@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis(colis_id: int, db: DBSession):

    return ColisService(db).get_by_id(colis_id)


# =========================================
# Update parcel information
# =========================================

@router.patch("/{colis_id}", response_model=ColisResponse)
def update_colis(
    colis_id: int,
    data: ColisUpdate,
    db: DBSession
):

    return ColisService(db).update(colis_id, data)


# =========================================
# Assign courier
# =========================================

@router.patch(
    "/{colis_id}/assign",
    response_model=ColisResponse
)
def assign_livreur(
    colis_id: int,
    data: ColisAssignLivreur,
    db: DBSession
):

    return ColisService(db).assign_livreur(colis_id, data)


# =========================================
# Change parcel status
# =========================================

@router.patch(
    "/{colis_id}/status",
    response_model=ColisResponse
)
def update_colis_status(
    colis_id: int,
    data: ColisStatusUpdate,
    db: DBSession
):

    return ColisService(db).update_status(colis_id, data)


# =========================================
# Retrieve delivery history
# =========================================

@router.get(
    "/{colis_id}/history",
    response_model=list[HistoriqueLivraisonResponse]
)
def get_colis_history(colis_id: int, db: DBSession):

    return ColisService(db).get_history(colis_id)