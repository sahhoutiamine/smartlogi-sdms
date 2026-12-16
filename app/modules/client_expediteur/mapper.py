from app.modules.client_expediteur.models import ClientExpediteur
from app.modules.client_expediteur.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
    ClientExpediteurResponse
)


def to_model(data: ClientExpediteurCreate) -> ClientExpediteur:
    return ClientExpediteur(**data.model_dump())


def update_model(
    model: ClientExpediteur,
    data: ClientExpediteurUpdate
) -> ClientExpediteur:

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(model, field, value)

    return model


def to_response(model: ClientExpediteur) -> ClientExpediteurResponse:
    return ClientExpediteurResponse.model_validate(model)