from fastapi import APIRouter, Query, Response, status

from app.core.dependencies import DBSession
from app.modules.livreur.service import LivreurService

from typing import Annotated

from app.shared.pagination import PaginatedResponse
from app.modules.livreur.schemas import LivreurFilters

from app.modules.livreur.schemas import (
    LivreurCreate,
    LivreurUpdate,
    LivreurResponse
)


router = APIRouter(
    prefix="/livreurs",
    tags=["Livreurs"]
)


@router.post(
    "",
    response_model=LivreurResponse,
    status_code=status.HTTP_201_CREATED
)
def create_livreur(data: LivreurCreate, db: DBSession):

    return LivreurService(db).create(data)


@router.get(
    "",
    response_model=PaginatedResponse[LivreurResponse]
)
def get_livreurs(
    db: DBSession,
    params: Annotated[LivreurFilters, Query()]
):

    return LivreurService(db).get_paginated(params)


@router.get(
    "/zone/{zone_id}",
    response_model=list[LivreurResponse]
)
def get_livreurs_by_zone(zone_id: int, db: DBSession):

    return LivreurService(db).get_by_zone(zone_id)


@router.get(
    "/zone/{zone_id}/available",
    response_model=list[LivreurResponse]
)
def get_available_livreurs(zone_id: int, db: DBSession):

    return LivreurService(db).get_available_by_zone(zone_id)


@router.get("/{livreur_id}", response_model=LivreurResponse)
def get_livreur(livreur_id: int, db: DBSession):

    return LivreurService(db).get_by_id(livreur_id)


@router.patch("/{livreur_id}", response_model=LivreurResponse)
def update_livreur(
    livreur_id: int,
    data: LivreurUpdate,
    db: DBSession
):

    return LivreurService(db).update(livreur_id, data)


@router.delete(
    "/{livreur_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_livreur(livreur_id: int, db: DBSession):

    LivreurService(db).delete(livreur_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)