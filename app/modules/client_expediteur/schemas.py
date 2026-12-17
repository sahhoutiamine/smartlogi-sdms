from datetime import datetime
from typing import Literal
from app.shared.pagination import SearchParams
from pydantic import EmailStr

from app.shared.validators import (
    AppSchema,
    ResponseSchema,
    UpdateSchema,
    Name,
    Address,
    PhoneNumber
)


class ClientExpediteurBase(AppSchema):
    nom: Name
    prenom: Name
    email: EmailStr
    telephone: PhoneNumber
    adresse: Address
    ville: Name


class ClientExpediteurCreate(ClientExpediteurBase):
    pass


class ClientExpediteurUpdate(UpdateSchema):
    nom: Name | None = None
    prenom: Name | None = None
    email: EmailStr | None = None
    telephone: PhoneNumber | None = None
    adresse: Address | None = None
    ville: Name | None = None


class ClientExpediteurResponse(
    ClientExpediteurBase,
    ResponseSchema
):
    id: int
    created_at: datetime
    updated_at: datetime
    
    
class ClientExpediteurFilters(SearchParams):

    ville: Name | None = None

    sort_by: Literal[
        "id",
        "nom",
        "prenom",
        "ville",
        "created_at"
    ] = "created_at"