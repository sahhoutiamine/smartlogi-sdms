from datetime import datetime

from pydantic import Field

from app.modules.colis.enums import StatutColis

from app.shared.validators import (
    AppSchema,
    ResponseSchema,
    PositiveId
)


class HistoriqueLivraisonBase(AppSchema):
    colis_id: PositiveId

    ancien_statut: StatutColis | None = None
    nouveau_statut: StatutColis

    commentaire: str | None = Field(
        default=None,
        max_length=1000
    )

    localisation: str | None = Field(
        default=None,
        max_length=255
    )


class HistoriqueLivraisonCreate(HistoriqueLivraisonBase):
    pass


class HistoriqueLivraisonResponse(
    HistoriqueLivraisonBase,
    ResponseSchema
):
    id: int
    date_changement: datetime