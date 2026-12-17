from fastapi import APIRouter, Query, Response, status

from app.core.dependencies import DBSession
from app.modules.destinataire.service import DestinataireService

from app.modules.destinataire.schemas import (
    DestinataireCreate,
    DestinataireUpdate,
    DestinataireResponse
)

from typing import Annotated

from app.shared.pagination import PaginatedResponse

from app.modules.destinataire.schemas import DestinataireFilters

router = APIRouter(
    prefix="/destinataires",
    tags=["Destinataires"]
)


@router.post(
    "",
    response_model=DestinataireResponse,
    status_code=status.HTTP_201_CREATED
)
def create_destinataire(data: DestinataireCreate, db: DBSession):

    return DestinataireService(db).create(data)


@router.get("", response_model=list[DestinataireResponse])
def get_destinataires(
    db: DBSession,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100)
):

    return DestinataireService(db).get_all(skip, limit)


@router.get(
    "",
    response_model=PaginatedResponse[DestinataireResponse]
)
def get_destinataires(
    db: DBSession,
    params: Annotated[DestinataireFilters, Query()]
):

    return DestinataireService(db).get_paginated(params)

@router.patch(
    "/{destinataire_id}",
    response_model=DestinataireResponse
)
def update_destinataire(
    destinataire_id: int,
    data: DestinataireUpdate,
    db: DBSession
):

    return DestinataireService(db).update(destinataire_id, data)


@router.delete(
    "/{destinataire_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_destinataire(destinataire_id: int, db: DBSession):

    DestinataireService(db).delete(destinataire_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)