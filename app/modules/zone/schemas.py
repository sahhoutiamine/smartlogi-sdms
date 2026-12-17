from datetime import datetime
from typing import Literal
from app.shared.pagination import SearchParams
from pydantic import Field

from app.shared.validators import (
    AppSchema,
    ResponseSchema,
    UpdateSchema,
    Name,
    Description
)


class ZoneBase(AppSchema):
    nom: Name
    ville: Name

    code_postal: str | None = Field(
        default=None,
        pattern=r"^\d{5}$"
    )

    description: Description | None = None
    active: bool = True


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(UpdateSchema):
    nullable_fields = {"code_postal", "description"}

    nom: Name | None = None
    ville: Name | None = None

    code_postal: str | None = Field(
        default=None,
        pattern=r"^\d{5}$"
    )

    description: Description | None = None
    active: bool | None = None


class ZoneResponse(ZoneBase, ResponseSchema):
    id: int
    created_at: datetime
    updated_at: datetime
    

class ZoneFilters(SearchParams):

    ville: Name | None = None

    active: bool | None = None

    sort_by: Literal[
        "id",
        "nom",
        "ville",
        "created_at"
    ] = "created_at"