from app.modules.livreur.models import Livreur
from app.modules.livreur.schemas import (
    LivreurCreate,
    LivreurUpdate,
    LivreurResponse
)


def to_model(data: LivreurCreate) -> Livreur:
    return Livreur(**data.model_dump())


def update_model(
    model: Livreur,
    data: LivreurUpdate
) -> Livreur:

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(model, field, value)

    return model


def to_response(model: Livreur) -> LivreurResponse:
    return LivreurResponse.model_validate(model)