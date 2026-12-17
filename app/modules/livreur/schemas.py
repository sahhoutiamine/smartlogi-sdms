from datetime import datetime

from pydantic import EmailStr

from typing import Literal
from app.shared.pagination import SearchParams

from app.shared.validators import (
    AppSchema,
    ResponseSchema,
    UpdateSchema,
    Name,
    PhoneNumber,
    PositiveId
)


class LivreurBase(AppSchema):
    nom: Name
    prenom: Name
    telephone: PhoneNumber
    email: EmailStr
    zone_id: PositiveId
    disponible: bool = True


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(UpdateSchema):
    nom: Name | None = None
    prenom: Name | None = None
    telephone: PhoneNumber | None = None
    email: EmailStr | None = None
    zone_id: PositiveId | None = None
    disponible: bool | None = None


class LivreurResponse(LivreurBase, ResponseSchema):
    id: int
    created_at: datetime
    updated_at: datetime
    
    
class LivreurFilters(SearchParams):

    zone_id: PositiveId | None = None

    disponible: bool | None = None

    sort_by: Literal[
        "id",
        "nom",
        "prenom",
        "created_at"
    ] = "created_at"