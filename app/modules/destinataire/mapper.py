from app.modules.destinataire.models import Destinataire
from app.modules.destinataire.schemas import (
    DestinataireCreate,
    DestinataireUpdate,
    DestinataireResponse
)


def to_model(data: DestinataireCreate) -> Destinataire:
    return Destinataire(**data.model_dump())


def update_model(
    model: Destinataire,
    data: DestinataireUpdate
) -> Destinataire:

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(model, field, value)

    return model


def to_response(model: Destinataire) -> DestinataireResponse:
    return DestinataireResponse.model_validate(model)