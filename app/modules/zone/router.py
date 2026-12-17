from fastapi import APIRouter, Query, Response, status

from app.core.dependencies import DBSession
from app.modules.zone.service import ZoneService
from typing import Annotated

from app.shared.pagination import PaginatedResponse
from app.modules.zone.schemas import ZoneFilters
from app.modules.zone.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


router = APIRouter(
    prefix="/zones",
    tags=["Zones"]
)


@router.post(
    "",
    response_model=ZoneResponse,
    status_code=status.HTTP_201_CREATED
)
def create_zone(data: ZoneCreate, db: DBSession):

    return ZoneService(db).create(data)


@router.get(
    "",
    response_model=PaginatedResponse[ZoneResponse]
)
def get_zones(
    db: DBSession,
    params: Annotated[ZoneFilters, Query()]
):

    return ZoneService(db).get_paginated(params)


@router.get("/active", response_model=list[ZoneResponse])
def get_active_zones(db: DBSession):

    return ZoneService(db).get_active()


@router.get("/ville/{ville}", response_model=list[ZoneResponse])
def get_zones_by_ville(ville: str, db: DBSession):

    return ZoneService(db).get_by_ville(ville)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(zone_id: int, db: DBSession):

    return ZoneService(db).get_by_id(zone_id)


@router.patch("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: int,
    data: ZoneUpdate,
    db: DBSession
):

    return ZoneService(db).update(zone_id, data)


@router.delete(
    "/{zone_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_zone(zone_id: int, db: DBSession):

    ZoneService(db).delete(zone_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)