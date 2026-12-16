from app.modules.zone.models import Zone
from app.modules.zone.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


def to_model(data: ZoneCreate) -> Zone:
    return Zone(**data.model_dump())


def update_model(
    model: Zone,
    data: ZoneUpdate
) -> Zone:

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(model, field, value)

    return model


def to_response(model: Zone) -> ZoneResponse:
    return ZoneResponse.model_validate(model)