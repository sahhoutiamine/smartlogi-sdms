from app.modules.colis.models import Colis
from app.modules.colis.enums import StatutColis

from app.modules.colis.schemas import (
    ColisCreate,
    ColisUpdate,
    ColisResponse
)


def to_model(
    data: ColisCreate,
    numero_suivi: str
) -> Colis:

    return Colis(
        **data.model_dump(),
        numero_suivi=numero_suivi,
        statut=StatutColis.CREE
    )


def update_model(
    model: Colis,
    data: ColisUpdate
) -> Colis:

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(model, field, value)

    return model


def to_response(model: Colis) -> ColisResponse:
    return ColisResponse.model_validate(model)