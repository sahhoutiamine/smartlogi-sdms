from datetime import datetime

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