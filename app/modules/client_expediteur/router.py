from fastapi import APIRouter, Query, Response, status

from app.core.dependencies import DBSession

from app.modules.client_expediteur.service import (
    ClientExpediteurService
)

from app.modules.client_expediteur.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
    ClientExpediteurResponse
)

from typing import Annotated

from app.shared.pagination import PaginatedResponse

from app.modules.client_expediteur.schemas import (
    ClientExpediteurFilters
)

router = APIRouter(
    prefix="/clients-expediteurs",
    tags=["Clients expéditeurs"]
)


@router.post(
    "",
    response_model=ClientExpediteurResponse,
    status_code=status.HTTP_201_CREATED
)
def create_client(data: ClientExpediteurCreate, db: DBSession):

    return ClientExpediteurService(db).create(data)


@router.get(
    "",
    response_model=PaginatedResponse[ClientExpediteurResponse]
)
def get_clients(
    db: DBSession,
    params: Annotated[ClientExpediteurFilters, Query()]
):

    return ClientExpediteurService(db).get_paginated(params)

@router.get("/{client_id}", response_model=ClientExpediteurResponse)
def get_client(client_id: int, db: DBSession):

    return ClientExpediteurService(db).get_by_id(client_id)


@router.patch(
    "/{client_id}",
    response_model=ClientExpediteurResponse
)
def update_client(
    client_id: int,
    data: ClientExpediteurUpdate,
    db: DBSession
):

    return ClientExpediteurService(db).update(client_id, data)


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_client(client_id: int, db: DBSession):

    ClientExpediteurService(db).delete(client_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)