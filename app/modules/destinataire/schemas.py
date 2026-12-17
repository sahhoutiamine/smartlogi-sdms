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


class DestinataireBase(AppSchema):
    nom: Name
    prenom: Name
    telephone: PhoneNumber
    email: EmailStr | None = None
    adresse: Address
    ville: Name


class DestinataireCreate(DestinataireBase):
    pass


class DestinataireUpdate(UpdateSchema):
    nullable_fields = {"email"}

    nom: Name | None = None
    prenom: Name | None = None
    telephone: PhoneNumber | None = None
    email: EmailStr | None = None
    adresse: Address | None = None
    ville: Name | None = None


class DestinataireResponse(DestinataireBase, ResponseSchema):
    id: int
    created_at: datetime
    updated_at: datetime
    
class DestinataireFilters(SearchParams):

    ville: Name | None = None

    sort_by: Literal[
        "id",
        "nom",
        "prenom",
        "ville",
        "created_at"
    ] = "created_at"